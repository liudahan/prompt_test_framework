# 保持不变，无需修改
import Flask
app = Flask(__name__, template_folder='prompt_test_framework/templates', static_folder='prompt_test_framework/static')

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)
