# coding=utf-8

# jpg2heic 批量JPG图片转HEIC 支持配置文件
# v1.2 配置文件版
# 基于png2heic v6.2修改
# 需要ffmpeg mp4box exiftool
# Windows：ffmpeg(https://www.gyan.dev/ffmpeg/builds) gpac(https://gpac.io/downloads) exiftool(https://exiftool.org/index.html)
# macOS：brew install ffmpeg mp4box exiftool
# Linux：apt-get install ffmpeg mp4box exiftool

import os, sys, uuid, shutil
from multiprocessing import Pool, cpu_count
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import time
import subprocess

try:
    # 尝试导入配置文件
    import config as cfg
    
    # 从配置文件读取参数
    inPathOutPath = cfg.INPUT_OUTPUT_PATHS
    makeInDirInOutDir = cfg.CONVERSION_OPTIONS['make_in_dir_in_out_dir']
    copyExif = cfg.CONVERSION_OPTIONS['copy_exif']
    use10bit = cfg.CONVERSION_OPTIONS['use_10bit']
    useYuv444 = cfg.CONVERSION_OPTIONS['use_yuv444']
    coventHeic = cfg.CONVERSION_OPTIONS['convert_heic']
    deleteInFile = cfg.CONVERSION_OPTIONS['delete_original']
    
    max_workers = cfg.PERFORMANCE_OPTIONS['max_processes']
    thread_pool_size = cfg.PERFORMANCE_OPTIONS['thread_pool_size']
    use_progress_bar = cfg.PERFORMANCE_OPTIONS['show_progress_bar']
    batch_size = cfg.PERFORMANCE_OPTIONS.get('batch_size', 100)
    
    ffmpeg = cfg.TOOL_PATHS['ffmpeg']
    mp4box = cfg.TOOL_PATHS['mp4box']
    exiftool = cfg.TOOL_PATHS['exiftool']
    
    ffmpegArg = cfg.ADVANCED_OPTIONS['ffmpeg_args']
    hevc_crf = cfg.ADVANCED_OPTIONS['hevc_crf']
    encoding_preset = cfg.ADVANCED_OPTIONS['encoding_preset']
    
    verbose = cfg.LOGGING_OPTIONS['verbose']
    save_log = cfg.LOGGING_OPTIONS['save_log']
    log_file = cfg.LOGGING_OPTIONS['log_file']
    
    print("✓ 成功加载配置文件 config.py")
    
except ImportError:
    print("⚠ 未找到配置文件 config.py，使用默认设置")
    # 默认配置
    inPathOutPath = {
        'test/': 'output/',
    }
    
    makeInDirInOutDir = False
    copyExif = True
    use10bit = False
    useYuv444 = False
    coventHeic = False
    deleteInFile = False
    
    max_workers = min(cpu_count(), 8)
    thread_pool_size = min(cpu_count() * 2, 16)
    use_progress_bar = True
    batch_size = 100
    
    ffmpeg = 'ffmpeg'
    mp4box = 'mp4box'
    exiftool = 'exiftool'
    
    ffmpegArg = r'-deblock 1:1 -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2," '
    hevc_crf = 23
    encoding_preset = 'medium'
    
    verbose = True
    save_log = False
    log_file = 'jpg2heic.log'

# 构建FFmpeg参数
ffmpegArgHevc = ffmpegArg.rstrip() + f' -crf {hevc_crf} -psy-rd 0.4 -aq-strength 0.4 -preset {encoding_preset} -pix_fmt '
ffmpegArgHevc += ('yuv444p10le' if useYuv444 and use10bit else 'yuvj444p' if useYuv444 else 'yuv420p10le' if use10bit else 'yuvj420p')

# 全局统计
file_lock = threading.Lock()
processed_count = 0
error_count = 0

def log_message(message):
    """日志函数"""
    if verbose:
        print(message)
    if save_log:
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} - {message}\n")

def check_tool_availability(tool_name):
    """检查单个工具是否可用"""
    try:
        # 尝试不同的命令格式
        commands_to_try = [
            [tool_name, '-version'],
            [tool_name, '--version'],
            [tool_name, '-v'],
            [tool_name, '-h'],
        ]
        
        for cmd in commands_to_try:
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    return True
            except:
                continue
        
        # 如果都失败了，尝试用which/where查找
        find_cmd = 'where' if sys.platform.startswith('win') else 'which'
        result = subprocess.run([find_cmd, tool_name], capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            return True
            
    except Exception as e:
        pass
    
    return False

def check_dependencies():
    """检查依赖工具是否可用"""
    deps = {
        'ffmpeg': ffmpeg,
        'mp4box': mp4box
    }
    
    if copyExif:
        deps['exiftool'] = exiftool
    
    missing = []
    available = []
    
    for tool_display_name, tool_cmd in deps.items():
        if check_tool_availability(tool_cmd):
            available.append(tool_display_name)
        else:
            missing.append(tool_display_name)
    
    if available:
        log_message(f"✓ 找到依赖工具: {', '.join(available)}")
    
    if missing:
        log_message(f"✗ 缺少依赖工具: {', '.join(missing)}")
        log_message("请安装所需的依赖工具:")
        log_message("Windows: 下载并安装 ffmpeg, gpac, exiftool")
        log_message("macOS: brew install ffmpeg mp4box exiftool")
        log_message("Linux: apt-get install ffmpeg mp4box exiftool")
        log_message("")
        log_message("或者检查工具是否在PATH环境变量中")
        return False
    
    return True

def exec(cmd):
    """执行命令并返回结果，带错误处理"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode != 0:
            log_message(f"命令执行失败: {cmd}")
            if result.stderr:
                log_message(f"错误信息: {result.stderr[:200]}")
            return result.returncode
        return 0
    except Exception as e:
        log_message(f"执行命令异常: {cmd} - {str(e)}")
        return -1

def progress_bar(current, total, start_time):
    """显示进度条"""
    if not use_progress_bar or total == 0:
        return
    
    elapsed = time.time() - start_time
    if current > 0:
        eta = elapsed * (total - current) / current
        percentage = current / total * 100
        bar_length = 40
        filled_length = int(bar_length * current // total)
        bar = '█' * filled_length + '-' * (bar_length - filled_length)
        
        print(f'\r进度: |{bar}| {percentage:.1f}% [{current}/{total}] 已用: {elapsed:.1f}s 预计剩余: {eta:.1f}s', end='')
        if current == total:
            print()

def process_single_file(in_file, out_file, copy_exif=False):
    """处理单个文件，优化版本"""
    global processed_count, error_count
    
    try:
        # 检查输入文件是否存在
        if not os.path.exists(in_file):
            log_message(f"输入文件不存在: {in_file}")
            return False
        
        # 检查输出文件是否已存在
        if os.path.exists(out_file):
            log_message(f"输出文件已存在，跳过: {os.path.basename(out_file)}")
            return True
        
        # 生成临时文件（在输出目录中）
        temp_name = f"temp_{uuid.uuid4().hex[:8]}.hvc"
        tmp_file = os.path.join(os.path.dirname(out_file), temp_name)
        
        log_message(f"处理文件: {os.path.basename(in_file)} -> {os.path.basename(out_file)}")
        
        # 使用ffmpeg转换
        result1 = exec(f'{ffmpeg} -i "{in_file}" {ffmpegArgHevc} -f hevc "{tmp_file}"')
        if result1 != 0:
            log_message(f"FFmpeg转换失败: {os.path.basename(in_file)}")
            return False
        
        # 检查临时文件是否生成成功
        if not os.path.exists(tmp_file) or os.path.getsize(tmp_file) == 0:
            log_message(f"临时文件生成失败: {os.path.basename(in_file)}")
            return False
            
        # 使用mp4box创建HEIC
        result2 = exec(f'{mp4box} -add-image "{tmp_file}":primary -ab heic -new "{out_file}"')
        if result2 != 0:
            log_message(f"MP4Box转换失败: {os.path.basename(in_file)}")
            if os.path.exists(tmp_file):
                os.remove(tmp_file)
            return False
        
        # 检查输出文件是否生成成功
        if not os.path.exists(out_file) or os.path.getsize(out_file) == 0:
            log_message(f"输出文件生成失败: {os.path.basename(in_file)}")
            if os.path.exists(tmp_file):
                os.remove(tmp_file)
            return False
        
        # 复制EXIF信息
        if copy_exif and copyExif:
            try:
                result3 = exec(f'{exiftool} -TagsFromFile "{in_file}" "-all:all>all:all" "-unsafe" "{out_file}"')
                if result3 != 0:
                    log_message(f"EXIF复制失败: {os.path.basename(in_file)}")
                else:
                    # 删除exiftool生成的原始文件备份
                    backup_file = out_file + '_original'
                    if os.path.exists(backup_file):
                        os.remove(backup_file)
            except Exception as e:
                log_message(f"EXIF复制异常: {os.path.basename(in_file)} - {str(e)}")
        
        # 清理临时文件
        if os.path.exists(tmp_file):
            os.remove(tmp_file)
        
        # 删除原文件（如果启用）
        if deleteInFile:
            try:
                os.remove(in_file)
                log_message(f"删除原文件: {os.path.basename(in_file)}")
            except Exception as e:
                log_message(f"删除原文件失败: {os.path.basename(in_file)} - {str(e)}")
        
        with file_lock:
            processed_count += 1
        
        return True
        
    except Exception as e:
        log_message(f"处理文件异常: {os.path.basename(in_file)} - {str(e)}")
        with file_lock:
            error_count += 1
        return False

def process_files_in_thread(files_list, in_dir, out_dir):
    """在线程中处理文件列表"""
    results = []
    for in_file in files_list:
        rel_path = os.path.relpath(in_file, in_dir)
        
        if makeInDirInOutDir:
            out_file = os.path.join(out_dir, os.path.dirname(rel_path), os.path.splitext(os.path.basename(in_file))[0] + '.heic')
        else:
            out_file = os.path.join(out_dir, os.path.splitext(os.path.basename(in_file))[0] + '.heic')
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(out_file), exist_ok=True)
        
        result = process_single_file(in_file, out_file, copy_exif=True)
        results.append(result)
    
    return results

def process_directory(in_dir, out_dir):
    """处理单个目录"""
    if not os.path.exists(in_dir):
        log_message(f"输入目录不存在: {in_dir}")
        return
    
    # 获取所有jpg文件
    jpg_files = []
    for root, dirs, files in os.walk(in_dir):
        for file in files:
            if file.lower().endswith(('.jpg', '.jpeg')):
                jpg_files.append(os.path.join(root, file))
    
    if not jpg_files:
        log_message(f"在目录 {in_dir} 中未找到JPG文件")
        return
    
    total_files = len(jpg_files)
    log_message(f"找到 {total_files} 个JPG文件在目录 {in_dir}")
    
    start_time = time.time()
    
    # 使用线程池处理文件
    with ThreadPoolExecutor(max_workers=thread_pool_size) as executor:
        # 将文件分组，每组包含batch_size个文件
        file_groups = [jpg_files[i:i + batch_size] for i in range(0, len(jpg_files), batch_size)]
        
        futures = []
        for file_group in file_groups:
            future = executor.submit(process_files_in_thread, file_group, in_dir, out_dir)
            futures.append(future)
        
        # 等待所有任务完成并显示进度
        completed = 0
        for future in as_completed(futures):
            results = future.result()
            completed += len(results)
            progress_bar(completed, total_files, start_time)
    
    elapsed_time = time.time() - start_time
    log_message(f"处理完成: {in_dir} -> {out_dir}")
    log_message(f"总计: {total_files}, 成功: {processed_count}, 失败: {error_count}, 用时: {elapsed_time:.1f}秒")

def main():
    """主函数"""
    print("JPG2HEIC 批量转换工具 v1.2 (配置文件版)")
    print("=" * 50)
    
    # 检查依赖
    if not check_dependencies():
        return
    
    print(f"使用设置: CRF={hevc_crf}, 预设={encoding_preset}, 10bit={use10bit}, YUV444={useYuv444}")
    print(f"性能设置: 进程数={max_workers}, 线程池大小={thread_pool_size}")
    print("=" * 50)
    
    # 处理所有配置的目录
    for in_path, out_path in inPathOutPath.items():
        if os.path.exists(in_path):
            process_directory(in_path, out_path)
        else:
            log_message(f"输入路径不存在: {in_path}")
    
    print("\n🎉 所有转换任务完成！")

if __name__ == '__main__':
    main()