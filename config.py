# JPG2HEIC 配置文件
# 这个文件包含了所有可配置的参数
# 修改后运行 jpg2heic_config.py 即可生效

# 输入输出路径配置
# 格式: '输入目录': '输出目录'
# Windows路径需要将\改为/
INPUT_OUTPUT_PATHS = {
    'input/': 'output/',

}

# 转换选项
CONVERSION_OPTIONS = {
    # 在输出目录创建输入文件夹名的子文件夹
    'make_in_dir_in_out_dir': False,
    
    # 复制EXIF信息（需要exiftool）
    'copy_exif': True,
    
    # 使用10bit色深（更好的颜色质量，但兼容性较差）
    'use_10bit': False,
    
    # 使用yuv444色彩空间（更好的颜色，但Android不兼容）
    'use_yuv444': False,
    
    # 转换已有的HEIC文件
    'convert_heic': False,
    
    # 转换完成后删除原文件（谨慎使用！）
    'delete_original': False,
}

# 性能选项
PERFORMANCE_OPTIONS = {
    # 最大进程数（默认使用CPU核心数，最大8个）
    'max_processes': min(__import__('multiprocessing').cpu_count(), 8),
    
    # 每个进程的线程池大小
    'thread_pool_size': min(__import__('multiprocessing').cpu_count() * 2, 16),
    
    # 显示进度条
    'show_progress_bar': True,
    
    # 批量处理大小（每批处理的文件数）（增大批次减少开销）
    'batch_size': 200,
}

# 工具路径（如果已加入PATH环境变量可保持默认）
TOOL_PATHS = {
    'ffmpeg': 'ffmpeg',
    'mp4box': 'mp4box',
    'exiftool': 'exiftool',
}

# 高级选项 - 这里可以调整输出质量！！！
ADVANCED_OPTIONS = {
    # FFmpeg参数（高级用户）- 移除deblock等复杂滤镜以提升速度
    'ffmpeg_args': r'-vf "scale=trunc(iw/2)*2:trunc(ih/2)*2,"',
    
    # HEVC编码质量（CRF值，越小质量越好，文件越大）
    # 常用值: 5(极高质量), 10(高质量), 15(良好质量), 20(中等质量), 23(标准质量)
    'hevc_crf': 23,
    
    # 编码预设（影响速度和质量：ultrafast, superfast, veryfast, faster, fast, medium, slow, slower, veryslow）
    'encoding_preset': 'veryfast',  # 改为veryfast，极速模式
}

# 日志选项
LOGGING_OPTIONS = {
    # 显示详细日志
    'verbose': True,
    
    # 保存日志文件
    'save_log': False,
    
    # 日志文件路径
    'log_file': 'jpg2heic.log',
}

# 质量预设（方便快速选择）
QUALITY_PRESETS = {
    '极高': {'hevc_crf': 5, 'encoding_preset': 'slower'},
    '高': {'hevc_crf': 10, 'encoding_preset': 'veryslow'},
    '良好': {'hevc_crf': 15, 'encoding_preset': 'slow'},
    '中等': {'hevc_crf': 20, 'encoding_preset': 'medium'},
    '快速': {'hevc_crf': 23, 'encoding_preset': 'fast'},
    '极速': {'hevc_crf': 28, 'encoding_preset': 'ultrafast'},
}

# 使用说明：
# 1. 修改上面的参数来调整转换设置
# 2. 重点调整 ADVANCED_OPTIONS 中的 'hevc_crf' 和 'encoding_preset'
# 3. 保存文件后运行：python jpg2heic_config.py
# 4. 如果想快速选择质量，可以复制 QUALITY_PRESETS 中的值到 ADVANCED_OPTIONS

# 示例：使用高质量设置
# ADVANCED_OPTIONS = {
#     'ffmpeg_args': r'-deblock 1:1 -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2,"',
#     'hevc_crf': 5,           # 极高质量
#     'encoding_preset': 'slower',  # 更慢但更好
# }