from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return "<h1>✅ 服务器连接成功！这是学校服务器的可视化页面</h1>"

if __name__ == '__main__':
    # 关键：监听 0.0.0.0，端口 8888
    app.run(host='0.0.0.0', port=8888, debug=True)