# Excel数据可视化工具

一个基于Python Flask的Web应用程序，用于导入Excel文件、可视化数据并导出高质量图片。

## 功能特点

- **文件读取**：支持导入.xls和.xlsx格式的Excel文件
- **数据可视化**：提供多种图表类型和样式选择，已修复图表样式问题和中文显示问题
- **导出图片**：可将生成的可视化图表导出为高质量PNG图片
- **用户友好界面**：现代化的响应式设计，操作简单直观

## 技术栈

- Python 3.12.0
- Flask - Web框架
- Pandas - 数据处理
- Matplotlib - 图表绘制
- Seaborn - 数据可视化美化
- Bootstrap - 前端UI框架

## 安装和运行说明

### 前提条件

- 已安装Anaconda
- 已创建名为`vdata`的虚拟环境（Python 3.12.0）

### 安装步骤

1. 打开Anaconda Prompt终端

2. 激活vdata虚拟环境：
   ```bash
   conda activate vdata
   ```

3. 导航到项目目录：
   ```bash
   cd D:\TRAE_PRO\datavis_pro
   ```

4. 安装项目依赖：
   ```bash
   pip install -r requirements.txt
   ```

### 运行应用程序

在Anaconda Prompt终端中（确保已激活vdata环境），执行以下命令：

```bash
python app.py
```

应用程序启动后，在浏览器中访问：http://127.0.0.1:5000/

## 使用指南

1. **上传Excel文件**：在首页点击上传按钮，选择您的.xls或.xlsx文件

2. **配置可视化参数**：
   - 选择图表类型（折线图、柱状图、散点图、饼图、热力图）
   - 选择X轴和Y轴的数据列
   - 输入图表标题
   - 选择图表样式（默认样式(ggplot)、Seaborn样式）

3. **生成图表**：点击"生成图表"按钮查看可视化结果

4. **导出图片**：点击"下载图表"按钮将可视化结果保存为PNG图片

## 项目结构

```
datavis_pro/
├── app.py             # 应用程序主入口
├── requirements.txt   # 项目依赖列表
├── .gitignore         # Git忽略配置
├── uploads/           # 上传文件的临时存储目录
└── templates/         # HTML模板文件
    ├── index.html     # 主页面
    ├── visualize.html # 可视化参数配置页面
    └── result.html    # 结果展示页面
```

## 注意事项

- 确保您的Excel文件格式正确，并且数据结构清晰
- 所有上传的文件仅在内存中处理，不会被永久保存
- 如果遇到中文字体显示问题，程序已配置支持中文显示
- 如需要修改应用程序的端口或调试模式，请编辑app.py文件中的相关配置

## 常见问题

1. **依赖安装失败**：
   - 尝试更新pip：`pip install --upgrade pip`
   - 手动安装各个依赖包

2. **中文字体显示异常**：
   - 确保您的系统中安装了中文字体
   - 程序已配置支持SimHei、WenQuanYi Micro Hei和Heiti TC等中文字体

3. **图表生成错误**：
   - 检查您选择的数据列是否包含有效数据
   - 确保数值列中不包含非数值类型的数据

## 许可证

MIT License