import os
import io
import base64
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, jsonify
from werkzeug.utils import secure_filename

# 设置matplotlib支持中文显示
plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]
plt.rcParams["axes.unicode_minus"] = False  # 解决负号显示问题

app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey'
app.config['UPLOAD_FOLDER'] = 'uploads/'
app.config['ALLOWED_EXTENSIONS'] = {'xls', 'xlsx'}

# 确保上传文件夹存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# 存储当前处理的数据和图表
current_data = None
current_plot = None

# 检查文件扩展名是否允许
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# 读取Excel文件
def read_excel(file_path):
    try:
        if file_path.endswith('.xlsx'):
            return pd.read_excel(file_path, engine='openpyxl')
        else:
            return pd.read_excel(file_path)
    except Exception as e:
        raise Exception(f"读取文件失败: {str(e)}")

# 生成可视化图表
def generate_plot(data, plot_type, x_column, y_column, title, style):
    plt.figure(figsize=(12, 6))
    
    # 设置样式，删除可能导致全黑全白的默认模式和暗黑模式
    if style == 'seaborn':
        sns.set_style("whitegrid")
        # 在应用seaborn样式后重新设置中文显示参数，确保中文正常显示
        plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]
        plt.rcParams["axes.unicode_minus"] = False
    else:
        # 使用matplotlib的ggplot样式作为默认，更加美观
        plt.style.use('ggplot')
    
    # 根据选择的图表类型生成图表
    if plot_type == 'line':
        sns.lineplot(x=data[x_column], y=data[y_column])
    elif plot_type == 'bar':
        sns.barplot(x=data[x_column], y=data[y_column])
    elif plot_type == 'scatter':
        sns.scatterplot(x=data[x_column], y=data[y_column])
    elif plot_type == 'pie':
        data.groupby(x_column).sum()[y_column].plot(kind='pie', autopct='%1.1f%%')
        plt.ylabel('')
    elif plot_type == 'heatmap':
        # 对于热力图，使用相关性矩阵
        corr = data.select_dtypes(include=['float64', 'int64']).corr()
        sns.heatmap(corr, annot=True, cmap='coolwarm')
    
    # 设置标题和标签，确保所有图表类型的标签都能正确显示
    plt.title(title, fontsize=16)
    if plot_type != 'pie' and plot_type != 'heatmap':
        plt.xlabel(x_column, fontsize=12)
        plt.ylabel(y_column, fontsize=12)
    
    plt.tight_layout()
    
    # 保存图表到内存
    img = io.BytesIO()
    plt.savefig(img, format='png', dpi=300)
    img.seek(0)
    plt.close()
    
    return img

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    global current_data
    
    # 检查是否有文件上传
    if 'file' not in request.files:
        flash('没有文件部分')
        return redirect(request.url)
    
    file = request.files['file']
    
    # 检查文件名是否为空
    if file.filename == '':
        flash('没有选择文件')
        return redirect(request.url)
    
    # 检查文件类型是否允许
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        try:
            # 读取Excel文件
            current_data = read_excel(file_path)
            
            # 获取列名和数据预览
            columns = current_data.columns.tolist()
            data_preview = current_data.head(5).to_html(classes='table table-striped', index=False)
            
            # 删除临时文件
            os.remove(file_path)
            
            return render_template('visualize.html', columns=columns, data_preview=data_preview)
        except Exception as e:
            flash(f"处理文件时出错: {str(e)}")
            return redirect(url_for('index'))
    else:
        flash('只允许上传.xls和.xlsx文件')
        return redirect(url_for('index'))

@app.route('/visualize', methods=['POST'])
def visualize_data():
    global current_data, current_plot
    
    if current_data is None:
        flash('没有数据可供可视化')
        return redirect(url_for('index'))
    
    # 获取表单数据
    plot_type = request.form.get('plot_type')
    x_column = request.form.get('x_column')
    y_column = request.form.get('y_column') if plot_type != 'heatmap' else None
    title = request.form.get('title')
    style = request.form.get('style', 'default')
    
    try:
        # 生成图表
        current_plot = generate_plot(current_data, plot_type, x_column, y_column, title, style)
        
        # 将图表转换为base64以在网页中显示
        plot_url = base64.b64encode(current_plot.getvalue()).decode('utf8')
        current_plot.seek(0)  # 重置文件指针
        
        return render_template('result.html', plot_url=plot_url, title=title)
    except Exception as e:
        flash(f"生成可视化图表时出错: {str(e)}")
        columns = current_data.columns.tolist()
        data_preview = current_data.head(5).to_html(classes='table table-striped', index=False)
        return render_template('visualize.html', columns=columns, data_preview=data_preview)

@app.route('/download')
def download_plot():
    global current_plot
    
    if current_plot is None:
        flash('没有可下载的图表')
        return redirect(url_for('index'))
    
    current_plot.seek(0)  # 重置文件指针
    return send_file(current_plot, mimetype='image/png', as_attachment=True, download_name='data_visualization.png')

@app.route('/get_columns')
def get_columns():
    global current_data
    
    if current_data is None:
        return jsonify({'error': '没有可用数据'})
    
    columns = current_data.columns.tolist()
    # 识别数值列
    numeric_columns = current_data.select_dtypes(include=['float64', 'int64']).columns.tolist()
    
    return jsonify({
        'columns': columns,
        'numeric_columns': numeric_columns
    })

if __name__ == '__main__':
    app.run(debug=True)