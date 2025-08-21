#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Prompt测试框架主入口
"""

from prompt_mutator.mutator import PromptMutator
from test_runner.runner import TestRunner
from analyzer.analyzer import ResultAnalyzer
from model_comparison import run_model_comparison


def main():
    print("欢迎使用Prompt测试框架")
    print("请选择要执行的操作：")
    print("1. 运行测试")
    print("2. 分析结果")
    print("3. 生成报告")
    print("4. 启动Web界面")
    print("5. 模型对比测试")
    print("6. 退出")
    
    while True:
        choice = input("请输入选项编号: ")
        
        if choice == "1":
            run_tests()
        elif choice == "2":
            analyze_results()
        elif choice == "3":
            generate_report()
        elif choice == "4":
            start_web_interface()
        elif choice == "5":
            run_model_comparison()
        elif choice == "6":
            print("感谢使用Prompt测试框架，再见！")
            break
        else:
            print("无效选项，请重新输入。")


def run_tests():
    """
    运行测试
    """
    print("开始运行测试...")
    
    # 初始化组件
    mutator = PromptMutator()
    runner = TestRunner("placeholder_api_key")
    
    # 这里应该加载实际的模板文件
    # 为了演示，我们使用一个简单的模板
    template = {
        "name": "示例模板",
        "task_type": "classification",
        "prompt": "请对以下文本进行情感分类: {input_text}",
        "variables": ["input_text"],
        "expected_output": "返回文本的情感极性（正面/负面/中性）"
    }
    
    # 执行变异
    mutated_template = mutator.mutate(template, "rewording")
    
    # 定义测试变量
    variables = {
        "input_text": "今天天气真好！"
    }
    
    # 运行测试
    result = runner.run_test(mutated_template, variables)
    
    # 保存结果到项目目录下
    import json
    import os
    project_dir = os.path.dirname(os.path.abspath(__file__))
    result_path = os.path.join(project_dir, "test_result.json")
    with open(result_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"测试完成，结果已保存到 {result_path}")


def analyze_results():
    """
    分析结果
    """
    print("开始分析结果...")
    
    # 检查结果文件是否存在
    import os
    project_dir = os.path.dirname(os.path.abspath(__file__))
    result_path = os.path.join(project_dir, "test_result.json")
    if not os.path.exists(result_path):
        print("未找到测试结果文件，请先运行测试。")
        return

    # 加载测试结果
    import json
    with open(result_path, "r", encoding="utf-8") as f:
        test_result = json.load(f)
    
    # 初始化分析器
    analyzer = ResultAnalyzer()
    
    # 分析结果
    report = analyzer.analyze([test_result])
    
    # 显示分析结果
    print(f"测试总数: {report['total_tests']}")
    print(f"成功率: {report['success_rate']:.2%}")
    print(f"平均响应长度: {report['average_response_length']:.2f}")
    
    print("结果分析完成。")


def generate_report():
    """
    生成报告
    """
    print("开始生成报告...")
    
    # 检查结果文件是否存在
    import os
    project_dir = os.path.dirname(os.path.abspath(__file__))
    result_path = os.path.join(project_dir, "test_result.json")
    if not os.path.exists(result_path):
        print("未找到测试结果文件，请先运行测试。")
        return

    # 加载测试结果
    import json
    with open(result_path, "r", encoding="utf-8") as f:
        test_result = json.load(f)
    
    # 初始化分析器
    analyzer = ResultAnalyzer()
    
    # 分析结果
    report = analyzer.analyze([test_result])
    
    # 生成报告内容
    report_content = f"""
# Prompt测试报告

## 测试概述
- 测试模板: {test_result['prompt_template']['name']}
- 测试变量: {test_result['variables']}
- 生成的Prompt: {test_result['prompt']}

## 测试结果
- 响应: {test_result['response']}
- 状态: {test_result['status']}

## 分析结果
- 测试总数: {report['total_tests']}
- 成功率: {report['success_rate']:.2%}
- 平均响应长度: {report['average_response_length']:.2f}
"""
    
    # 确保reports目录存在
    import os
    project_dir = os.path.dirname(os.path.abspath(__file__))
    reports_dir = os.path.join(project_dir, "reports")
    os.makedirs(reports_dir, exist_ok=True)

    # 保存报告
    report_path = os.path.join(reports_dir, "report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_content)

    print(f"报告已生成并保存到 {report_path}")


def start_web_interface():
    """
    启动Web界面
    """
    print("正在启动Web界面...")
    print("请在浏览器中访问: http://localhost:5000")
    
    # 导入并启动Web应用
    try:
        from web_app import app
        app.run(debug=False, host='0.0.0.0', port=5000)
    except ImportError as e:
        print(f"无法启动Web界面: {e}")
    except Exception as e:
        print(f"启动Web界面时发生错误: {e}")


if __name__ == "__main__":
    main()