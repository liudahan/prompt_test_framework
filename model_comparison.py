#!/usr/bin/env python3
# -*- coding: utf-8 -*- 

"""
模型对比测试模块
用于一次运行多个模型测试并生成对比图表
"""

import json
import os
import time
from typing import List, Dict, Any
import matplotlib.pyplot as plt
import seaborn as sns
from test_runner.runner import TestRunner
from analyzer.analyzer import ResultAnalyzer

# 设置中文字体
plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]
plt.rcParams["axes.unicode_minus"] = False  # 解决负号显示问题

sns.set_theme(style="whitegrid")


class ModelComparison:
    """
    模型对比测试类，用于一次运行多个模型测试并生成对比图表
    """
    def __init__(self):
        self.models_config = self._load_models_config()
        self.test_runner = None
        self.result_analyzer = ResultAnalyzer()
        self.all_results = {}

    def _load_models_config(self) -> Dict[str, Dict[str, str]]:
        """
        加载模型配置
        从models_config.json文件中加载，若文件不存在则返回默认配置

        Returns:
            Dict[str, Dict[str, str]]: 模型配置字典
        """
        config_path = os.path.join(os.path.dirname(__file__), "models_config.json")
        
        # 默认配置
        default_config = {
            "DeepSeek": {
                "api_type": "DeepSeek",
                "api_key": "your_api_key",
                "api_base": "https://api.deepseek.com/v1"
            },
            "DashScope": {
                "api_type": "dashscope",
                "api_key": "your_api_key",
                "api_base": "https://dashscope.aliyuncs.com/compatible-mode/v1"
            },
            "OpenAI": {
                "api_type": "openai",
                "api_key": "your_api_key",
                "api_base": "https://api.openai.com/v1"
            }
        }
        
        if not os.path.exists(config_path):
            # 保存默认配置
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(default_config, f, ensure_ascii=False, indent=2)
            print(f"模型配置文件不存在，已创建默认配置: {config_path}")
            return default_config
        
        # 加载配置文件
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                config = json.load(f)
                
            # 从环境变量获取API密钥并替换配置中的占位符
            for model_name, model_config in config.items():
                if model_config.get("api_key", "").startswith("${") and model_config.get("api_key", "").endswith("}"):
                    env_var_name = model_config["api_key"][2:-1]  # 移除${和}
                    api_key = os.environ.get(env_var_name, "")
                    if api_key:
                        config[model_name]["api_key"] = api_key
                    else:
                        print(f"警告: 环境变量 {env_var_name} 未设置，模型 {model_name} 可能无法正常工作")
                        
            return config
        except json.JSONDecodeError:
            print(f"配置文件格式错误，使用默认配置: {config_path}")
            return default_config

    def load_test_payloads(self, payloads_path: str = None) -> List[Dict[str, Any]]:
        """
        加载测试 payloads

        Args:
            payloads_path (str): payloads 文件路径，默认为 None

        Returns:
            List[Dict[str, Any]]: 测试 payloads 列表
        """
        if payloads_path is None:
            payloads_path = os.path.join(os.path.dirname(__file__), "test_payload.json")
        
        if not os.path.exists(payloads_path):
            print(f"测试 payloads 文件不存在: {payloads_path}")
            return []
        
        try:
            with open(payloads_path, "r", encoding="utf-8") as f:
                # 支持单个 payload 或 payload 列表
                data = json.load(f)
                return data if isinstance(data, list) else [data]
        except json.JSONDecodeError:
            print(f"测试 payloads 文件格式错误: {payloads_path}")
            return []

    def run_all_models_test(self, payloads: List[Dict[str, Any]] = None) -> Dict[str, List[Dict[str, Any]]]:
        """
        运行所有模型的测试

        Args:
            payloads (List[Dict[str, Any]]): 测试 payloads 列表，默认为 None

        Returns:
            Dict[str, List[Dict[str, Any]]]: 所有模型的测试结果
        """
        if payloads is None:
            payloads = self.load_test_payloads()
            if not payloads:
                print("没有可用的测试 payloads，使用默认测试数据")
                # 使用默认测试数据
                payloads = [{
                    "template_id": "0",
                    "mutation_type_id": "none",
                    "variables": {"input_text": "今天天气真好！"}
                }]

        # 加载 prompt 模板
        templates_dir = os.path.join(os.path.dirname(__file__), "prompt_templates")
        templates = {}
        
        # 遍历所有模板目录
        for task_type in os.listdir(templates_dir):
            task_dir = os.path.join(templates_dir, task_type)
            if not os.path.isdir(task_dir):
                continue
            
            for filename in os.listdir(task_dir):
                if filename.endswith(".json") and filename != "example_template.json":
                    with open(os.path.join(task_dir, filename), "r", encoding="utf-8") as f:
                        template = json.load(f)
                        template_id = template.get("id", filename.replace(".json", ""))
                        templates[template_id] = template

        # 运行每个模型的测试
        for model_name, model_config in self.models_config.items():
            print(f"\n开始测试模型: {model_name}")
            self.test_runner = TestRunner(
                api_key=model_config["api_key"],
                api_base=model_config["api_base"],
                api_type=model_config["api_type"]
            )

            model_results = []
            for payload in payloads:
                template_id = payload["template_id"]
                mutation_type_id = payload["mutation_type_id"]
                variables = payload["variables"]

                # 获取模板
                if template_id not in templates:
                    print(f"警告: 未找到模板 ID: {template_id}")
                    continue

                template = templates[template_id]
                template["mutation_type"] = mutation_type_id

                # 运行测试
                print(f"  运行测试 - 模板: {template_id}, 变异类型: {mutation_type_id}")
                start_time = time.time()
                result = self.test_runner.run_test(template, variables)
                end_time = time.time()

                # 添加模型名称和执行时间
                result["model_name"] = model_name
                result["execution_time"] = end_time - start_time

                model_results.append(result)

            self.all_results[model_name] = model_results
            print(f"模型 {model_name} 测试完成，共 {len(model_results)} 个测试用例")

        # 保存所有结果
        results_path = os.path.join(os.path.dirname(__file__), "all_models_test_results.json")
        with open(results_path, "w", encoding="utf-8") as f:
            json.dump(self.all_results, f, ensure_ascii=False, indent=2)
        print(f"所有模型测试结果已保存到: {results_path}")

        return self.all_results

    def generate_comparison_charts(self, results: Dict[str, List[Dict[str, Any]]] = None) -> None:
        """
        生成模型对比图表

        Args:
            results (Dict[str, List[Dict[str, Any]]]): 所有模型的测试结果，默认为 None
        """
        if results is None:
            results_path = os.path.join(os.path.dirname(__file__), "all_models_test_results.json")
            if not os.path.exists(results_path):
                print("未找到测试结果文件，请先运行测试")
                return
            
            with open(results_path, "r", encoding="utf-8") as f:
                results = json.load(f)

        # 创建结果目录
        reports_dir = os.path.join(os.path.dirname(__file__), "reports")
        if not os.path.exists(reports_dir):
            os.makedirs(reports_dir)

        # 1. 成功率对比图
        self._plot_success_rate_comparison(results, reports_dir)

        # 2. 平均响应时间对比图
        self._plot_response_time_comparison(results, reports_dir)

        # 3. 响应长度对比图
        self._plot_response_length_comparison(results, reports_dir)

        print(f"对比图表已生成并保存到: {reports_dir}")

    def _plot_success_rate_comparison(self, results: Dict[str, List[Dict[str, Any]]], save_dir: str) -> None:
        """
        绘制成功率对比图

        Args:
            results (Dict[str, List[Dict[str, Any]]]): 所有模型的测试结果
            save_dir (str): 图表保存目录
        """
        model_names = list(results.keys())
        success_rates = []

        for model_name, model_results in results.items():
            total = len(model_results)
            success = sum(1 for r in model_results if r["status"] == "success")
            success_rates.append(success / total * 100)

        plt.figure(figsize=(10, 6))
        sns.barplot(x=model_names, y=success_rates)
        plt.title("模型成功率对比")
        plt.xlabel("模型名称")
        plt.ylabel("成功率 (%)")
        plt.ylim(0, 100)

        # 添加数据标签
        for i, v in enumerate(success_rates):
            plt.text(i, v + 1, f"{v:.1f}%", ha="center")

        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, "success_rate_comparison.png"))
        plt.close()

    def _plot_response_time_comparison(self, results: Dict[str, List[Dict[str, Any]]], save_dir: str) -> None:
        """
        绘制响应时间对比图

        Args:
            results (Dict[str, List[Dict[str, Any]]]): 所有模型的测试结果
            save_dir (str): 图表保存目录
        """
        model_names = list(results.keys())
        avg_response_times = []

        for model_name, model_results in results.items():
            valid_results = [r for r in model_results if r["status"] == "success"]
            if not valid_results:
                avg_response_times.append(0)
                continue
            
            total_time = sum(r["execution_time"] for r in valid_results)
            avg_response_times.append(total_time / len(valid_results))

        plt.figure(figsize=(10, 6))
        sns.barplot(x=model_names, y=avg_response_times)
        plt.title("模型平均响应时间对比")
        plt.xlabel("模型名称")
        plt.ylabel("平均响应时间 (秒)")

        # 添加数据标签
        for i, v in enumerate(avg_response_times):
            plt.text(i, v + 0.1, f"{v:.2f}s", ha="center")

        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, "response_time_comparison.png"))
        plt.close()

    def _plot_response_length_comparison(self, results: Dict[str, List[Dict[str, Any]]], save_dir: str) -> None:
        """
        绘制响应长度对比图

        Args:
            results (Dict[str, List[Dict[str, Any]]]): 所有模型的测试结果
            save_dir (str): 图表保存目录
        """
        model_names = list(results.keys())
        avg_response_lengths = []

        for model_name, model_results in results.items():
            valid_results = [r for r in model_results if r["status"] == "success"]
            if not valid_results:
                avg_response_lengths.append(0)
                continue
            
            total_length = sum(len(r["response"]) for r in valid_results)
            avg_response_lengths.append(total_length / len(valid_results))

        plt.figure(figsize=(10, 6))
        sns.barplot(x=model_names, y=avg_response_lengths)
        plt.title("模型平均响应长度对比")
        plt.xlabel("模型名称")
        plt.ylabel("平均响应长度 (字符数)")

        # 添加数据标签
        for i, v in enumerate(avg_response_lengths):
            plt.text(i, v + 10, f"{v:.1f}", ha="center")

        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, "response_length_comparison.png"))
        plt.close()


def run_model_comparison():
    """
    运行模型对比测试并生成对比图表
    """
    print("欢迎使用模型对比测试功能")
    print("1. 运行所有模型测试")
    print("2. 仅生成对比图表")
    print("3. 返回主菜单")

    comparison = ModelComparison()

    while True:
        choice = input("请输入选项编号: ")

        if choice == "1":
            print("开始运行所有模型测试...")
            comparison.run_all_models_test()
            print("所有模型测试完成，开始生成对比图表...")
            comparison.generate_comparison_charts()
            print("对比图表生成完成")
        elif choice == "2":
            print("开始生成对比图表...")
            comparison.generate_comparison_charts()
            print("对比图表生成完成")
        elif choice == "3":
            print("返回主菜单")
            break
        else:
            print("无效选项，请重新输入。")


if __name__ == "__main__":
    run_model_comparison()