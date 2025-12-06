# JPG2HEIC 使用说明
工程基于https://github.com/zanjie1999/png2heic 的开源项目，改为jpg转heic，并使用多进程多线程技术提升转换速度。
## 简介
JPG2HEIC 是一个高性能的批量图片转换工具，专门用于将JPG/JPEG格式的图片转换为HEIC格式。

HEIC格式相比JPG可以节省40-60%的存储空间，同时保持相同的视觉质量，几乎无损压缩，肉眼无法分辨差异。

### 核心优势
- **极致压缩**：文件大小减半，画质不变，大幅减少空间占用
- **保留完整信息**：保留原目录树、修改日期以及EXIF图片信息
- **色彩优化**：使用yuvj420p色彩空间，缓解yuv420对比yuv444带来的偏色问题
- **兼容性优先**：默认配置即可达到全平台完美的兼容性
- **智能处理**：自动跳过已处理文件，临时文件自动清理

## 主要特性
- ✅ **多进程并行**：支持多进程并行处理不同目录
- ✅ **多线程加速**：每个进程内使用线程池处理文件
- ✅ **智能跳过**：自动跳过已存在的输出文件
- ✅ **进度显示**：实时显示转换进度和预计剩余时间
- ✅ **错误处理**：完善的错误处理和重试机制
- ✅ **性能优化**：优化的文件扫描和处理流程

## 系统要求
- Python 3.6+
- 依赖工具：
  - ffmpeg (视频/图片处理)
  - mp4box/gpac (HEIC容器处理)
  - exiftool (可选，用于EXIF信息复制)

## 安装依赖工具

### Windows
1. **FFmpeg**: 从 https://www.gyan.dev/ffmpeg/builds 下载
2. **GPAC/MP4Box**: 从 https://gpac.io/downloads 下载
3. **ExifTool**: 从 https://exiftool.org/index.html 下载（可选）

**快速安装方法**：
- 查看jpg2heic.py文件头部注释获取详细安装指导
- [视频教程：如何在Windows下安装](https://www.bilibili.com/video/BV1jefDYfEiB)
- Windows的HEIC支持：在微软商店安装HEIF插件，或是在cmd运行 `start ms-windows-store://pdp/?ProductId=9n4wgh0z6vhq` 安装HEVC插件，即可用自带的图片查看器查看，缩略图也有支持（LTSC系统需先补装商店）

### macOS
```bash
brew install ffmpeg mp4box exiftool
```

### Linux (Ubuntu/Debian)
```bash
sudo apt-get install ffmpeg gpac exiftool
```

## 使用方法

### 快速开始
1. 编辑配置文件 `config.py`，设置输入输出路径，转换参数
2. 运行转换脚本：
   ```bash
   python jpg2heic.py
   ```

### 配置文件说明
编辑 `config.py` 文件来配置转换选项：

```python
# 输入输出路径配置
INPUT_OUTPUT_PATHS = {
    '你的输入目录/': '你的输出目录/',
    'D:/Pictures/': 'D:/Pictures_HEIC/',
}

# 转换选项
CONVERSION_OPTIONS = {
    'copy_exif': True,      # 是否复制EXIF信息
    'use_10bit': False,      # 使用10bit色深（更好质量）
    'use_yuv444': False,     # 使用yuv444色彩空间
    'delete_original': False, # 转换后删除原文件（谨慎！）
}

# 性能选项
PERFORMANCE_OPTIONS = {
    'max_processes': 8,      # 最大进程数
    'thread_pool_size': 16,  # 线程池大小
    'show_progress_bar': True, # 显示进度条
}
```

### 性能调优

#### 进程数设置
- **默认值**: 使用CPU核心数，最大8个
- **建议**: 对于IO密集型任务，可以设置稍高于CPU核心数
- **注意**: 过多进程可能导致系统资源耗尽

#### 线程池大小
- **默认值**: CPU核心数 × 2，最大16个
- **建议**: 根据具体硬件和文件大小调整
- **SSD**: 可以设置更大值
- **HDD**: 建议设置较小值避免磁盘IO瓶颈

## 转换质量

### 编码参数
- **CRF值**: 10（高质量，文件较大）
- **预设**: veryslow（最慢但质量最好）
- **色彩空间**: yuvj420p（兼容性最好，缓解偏色问题）

**重要说明**：
- CRF值范围0-51，0为无损，数值越小质量越好文件越大，推荐5或10；但我自用设为23也能达到很好的画质
- 使用CPU压缩保证最佳画质，硬件加速虽然快但会使文件更大、质量更差

### 文件大小
相比原JPG文件，HEIC文件通常可以节省40-60%的存储空间，同时保持相同的视觉质量。

## 常见问题

### Q: 转换失败怎么办？
A: 检查以下几点：
1. 确认所有依赖工具已正确安装
2. 检查输入文件是否损坏
3. 确认磁盘空间充足
4. 查看控制台输出的错误信息

### Q: 转换速度很慢？
A: 尝试调整性能参数：
1. 增加进程数和线程池大小
2. 使用更快的编码预设（如`fast`代替`veryslow`）
3. 检查磁盘IO是否成为瓶颈

### Q: 输出文件质量不好？
A: 质量相关设置：
1. 减小CRF值（如设为5）获得更好质量
2. 启用10bit色深获得更好色彩
3. 使用yuv444色彩空间（但兼容性降低）

### Q: 如何处理大量文件？
A: 对于大量文件转换：
1. 使用较小的批处理大小
2. 分批处理，避免内存溢出
3. 监控系统资源使用情况

## 高级用法

### 自定义FFmpeg参数
编辑配置文件中的 `ADVANCED_OPTIONS` 部分：
```python
ADVANCED_OPTIONS = {
    'ffmpeg_args': r'-deblock 1:1 -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2,crop=1920:1080:0:0"',
    'hevc_crf': 5,           # 更高质量
    'encoding_preset': 'medium', # 平衡速度和质量
}
```

## 故障排除

### 依赖检查失败
运行前确保所有工具可用：
```bash
ffmpeg -version
mp4box -version
exiftool -version
```

**重要提示**：
- 想必没什么人真的会看文档，如果你看了，那还有个视频教你如何在Windows下安装
- 配置好了直接运行就会自动转换，无需复杂设置
- 临时文件大小约为原文件的1-2倍，确保有足够的磁盘空间

### 内存使用过高
如果遇到内存问题：
1. 减少进程数和线程数
2. 使用较小的批处理大小
3. 分批处理大量文件

### 磁盘空间不足
HEIC转换过程中会生成临时文件，确保有足够的磁盘空间：
- 临时文件大小约为原文件的1-2倍
- 最终输出文件约为原文件的40-60%

## 更新日志

### v1.2 (当前版本)
- ✅ 集成原版PNG2HEIC的核心特性
- ✅ 优化色彩空间使用yuvj420p
- ✅ 改进CRF值和编码预设配置
- ✅ 完善Windows HEIC支持说明
- ✅ 添加详细的依赖安装指导

### v1.1 
- ✅ 优化文件扫描和处理流程
- ✅ 添加进度条显示
- ✅ 改进错误处理和日志
- ✅ 添加依赖检查
- ✅ 优化内存使用

### v1.0
- ✅ 初始版本，支持多进程多线程
- ✅ 专注JPG转HEIC转换
- ✅ 基础配置文件支持

## 许可证
基于原PNG2HEIC项目修改，遵循相同的开源许可证。

## 项目背景
因为在网上没有找到将图片转为HEIC的工具，都是将HEIC转为JPG或是PNG的。写了一个Python3的脚本，方便放在性能强大的M1 Mac上和Linux上跑，同时也支持Windows。

## 相关项目
- [Go语言有损图片压缩工具](https://github.com/zanjie1999/mecopy) - 支持PNG和JPG，无需任何依赖

## 技术支持
如遇到问题，请：
1. 查看控制台输出的错误信息
2. 检查配置文件设置
3. 确保所有依赖工具正确安装
4. 尝试使用较小的测试集进行调试
5. 参考视频教程：[如何在Windows下安装](https://www.bilibili.com/video/BV1jefDYfEiB)