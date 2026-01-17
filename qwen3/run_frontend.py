import subprocess
import sys
import threading
import time
import webbrowser


def run_flask_app():
    """运行Flask应用"""
    from frontend.app import app
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)


if __name__ == "__main__":
    print("启动股票分析智能体前端...")
    print("访问 http://localhost:5000 查看界面")

    # 启动Flask应用
    flask_thread = threading.Thread(target=run_flask_app)
    flask_thread.daemon = True
    flask_thread.start()

    # 等待一段时间后打开浏览器
    time.sleep(3)
    webbrowser.open('http://localhost:5000')

    try:
        # 保持主线程运行
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n关闭股票分析智能体...")
        sys.exit(0)