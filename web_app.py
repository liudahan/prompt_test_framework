#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Prompt测试框架Web界面
"""

import os
import json
from flask import Flask, render_template, request, jsonify
from prompt_mutator.mutator import PromptMutator
from test_runner.runner import TestRunner
from analyzer.analyzer import ResultAnalyzer

# 存储模板缓存
_templates_cache = None

# 存储变异类型缓存
_mutation_types_cache = None

app = Flask(__name__, template_folder='prompt_test_framework/templates', static_folder='prompt_test_framework/static')

# 全局变量存储测试结果
test_results = []

# 确保所有错误都返回JSON格式
@app.errorhandler(404)
def not_found(e):
    """处理404错误，返回JSON格式的响应"""
    app.logger.error(f'404错误: {str(e)}')
    return jsonify({
        "status": "error",
        "message": "请求的资源不存在"
    }), 404

@app.errorhandler(405)
def method_not_allowed(e):
    """处理405错误，返回JSON格式的响应"""
    app.logger.error(f'405错误: {str(e)}')
    return jsonify({
        "status": "error",
        "message": "不支持的请求方法"
    }), 405

@app.errorhandler(Exception)
def handle_exception(e):
    """处理所有未捕获的异常，返回JSON格式的错误响应"""
    app.logger.error(f'未捕获的异常: {str(e)}', exc_info=True)
    return jsonify({
        "status": "error",
        "message": f"服务器错误: {str(e)}"
    }), 500


def load_templates():
    """
    加载所有Prompt模板并缓存
    """
    global _templates_cache
    
    # 如果缓存已存在，则直接返回
    if _templates_cache is not None:
        return _templates_cache
    
    templates = []
    
    # 获取当前脚本所在目录的绝对路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # 正确的模板目录路径
    template_dir = os.path.join(current_dir, "prompt_templates")
    
    app.logger.info(f'模板目录路径: {template_dir}')
    
    try:
        # 检查模板目录是否存在
        if not os.path.exists(template_dir):
            app.logger.error(f'模板目录不存在: {template_dir}')
            # 尝试创建模板目录
            os.makedirs(template_dir, exist_ok=True)
            app.logger.info(f'已创建模板目录: {template_dir}')
            return templates
        
        for root, dirs, files in os.walk(template_dir):
            for file in files:
                if file.endswith(".json"):
                    file_path = os.path.join(root, file)
                    app.logger.info(f'加载模板文件: {file_path}')
                    try:
                        with open(file_path, "r", encoding="utf-8") as f:
                            template = json.load(f)
                            # 添加模板路径信息
                            template["path"] = file_path
                            # 确保模板有ID字段
                            if "id" not in template:
                                template["id"] = str(len(templates))
                            templates.append(template)
                            app.logger.info(f'成功加载模板: {template.get("template_name", "未知")}')
                    except Exception as e:
                        app.logger.error(f'加载模板文件失败 {file_path}: {str(e)}')
                        continue
        
        app.logger.info(f'总共加载了 {len(templates)} 个模板')
        _templates_cache = templates
        return templates
    except Exception as e:
        app.logger.error(f'加载模板目录失败: {str(e)}')
        return []

def load_mutation_types():
    """
    加载所有变异类型
    """
    global _mutation_types_cache
    
    # 如果缓存已存在，则直接返回
    if _mutation_types_cache is not None:
        return _mutation_types_cache
    
    # 这里应该从配置文件或数据库加载变异类型
    # 为了简化，我们直接返回硬编码的变异类型
    mutation_types = [
        {"id": "none", "name": "无变异"},
        {"id": "add_noise", "name": "添加噪声"},
        {"id": "change_order", "name": "改变顺序"},
        {"id": "remove_details", "name": "删除细节"},
        {"id": "expand_details", "name": "扩展细节"},
        {"id": "change_tonality", "name": "改变语气"}
    ]
    
    _mutation_types_cache = mutation_types
    return mutation_types


@app.route('/')
def index():
    """
    主页面
    """
    return render_template('index.html')


@app.route('/api/templates')
def api_templates():
    """
    获取所有模板
    """
    templates = load_templates()
    # 只返回必要的信息
    simplified_templates = [{
        "id": template.get("id", str(i)),
        "name": template.get("template_name", "未命名模板")
    } for i, template in enumerate(templates)]
    return jsonify(simplified_templates)


@app.route('/api/mutation_types')
def api_mutation_types():
    """
    获取所有变异类型
    """
    mutation_types = load_mutation_types()
    return jsonify(mutation_types)


@app.route('/run_test', methods=['POST'])
def run_test():
    """
    运行测试
    """
    global test_results
    
    try:
        # 获取请求数据
        app.logger.info(f'收到测试请求: {request.url}')
        app.logger.info(f'请求头: {dict(request.headers)}')
        
        if not request.is_json:
            app.logger.error('请求不是JSON格式')
            return jsonify({
                "status": "error",
                "message": "请求必须是JSON格式"
            }), 400

        try:
            data = request.get_json(force=True)
        except Exception as e:
            app.logger.error(f'解析JSON数据失败: {str(e)}')
            return jsonify({
                "status": "error",
                "message": f"无法解析JSON数据: {str(e)}"
            }), 400

        if data is None:
            app.logger.error('JSON数据为空')
            return jsonify({
                "status": "error",
                "message": "无法解析JSON数据"
            }), 400

        template_id = data.get('template_id')
        input_text = data.get('input_text', '')
        mutation_type_id = data.get('mutation_type_id', 'none')
        api_key = data.get('api_key', '')
        api_type = data.get('api_type', 'dashscope')
        api_base = data.get('api_base', None)
        
        # 根据模板ID查找模板
        if not template_id:
            app.logger.error('未提供模板ID')
            return jsonify({
                "status": "error",
                "message": "请选择Prompt模板"
            }), 400
        
        templates = load_templates()
        template = None
        for t in templates:
            if t.get('id') == template_id:
                template = t
                break
        
        if not template:
            app.logger.error(f'未找到ID为 {template_id} 的模板')
            return jsonify({
                "status": "error",
                "message": f"未找到指定的模板"
            }), 404
        
        template_path = template['path']
        app.logger.info(f'找到模板: {template_path}')
        
        # 准备变量
        variables = {'input_text': input_text}
        
        # 加载模板内容
        app.logger.info(f'加载模板内容: {template_path}')
        try:
            with open(template_path, "r", encoding="utf-8") as f:
                template_content = json.load(f)
            app.logger.info(f'模板内容加载成功')
        except json.JSONDecodeError as e:
            app.logger.error(f'模板文件不是有效的JSON: {template_path}, 错误: {str(e)}')
            return jsonify({
                "status": "error",
                "message": f"模板文件格式错误: {str(e)}"
            }), 400
        except Exception as e:
            app.logger.error(f'加载模板失败: {template_path}, 错误: {str(e)}')
            return jsonify({
                "status": "error",
                "message": f"加载模板失败: {str(e)}"
            }), 500
        
        # 初始化组件
        app.logger.info('初始化组件')
        try:
            mutator = PromptMutator()
            app.logger.info('PromptMutator初始化成功')
        except Exception as e:
            app.logger.error(f'PromptMutator初始化失败: {str(e)}')
            return jsonify({
                "status": "error",
                "message": f"组件初始化失败: {str(e)}"
            }), 500

        try:
            # 处理DeepSeek API特殊情况
            if api_type in ['DeepSeek', 'deepseek-r1']:
                # 检查并修正API基础URL
                if not api_base or 'modelscope.cn' in api_base:
                    app.logger.warning('DeepSeek API基础URL不正确或未提供，使用默认值')
                    api_base = 'https://api.deepseek.com/v1'
                # 确保使用正确的模型名称
                app.logger.info(f'使用DeepSeek API，基础URL: {api_base}')
                # 统一API类型为'DeepSeek'
                api_type = 'DeepSeek'
            
            runner = TestRunner(api_key=api_key, api_base=api_base, api_type=api_type)
            app.logger.info('TestRunner初始化成功')
        except Exception as e:
            app.logger.error(f'TestRunner初始化失败: {str(e)}')
            return jsonify({
                "status": "error",
                "message": f"组件初始化失败: {str(e)}"
            }), 500
        
        # 执行变异（如果需要）
        app.logger.info(f'执行变异: {mutation_type_id}')
        try:
            if mutation_type_id != 'none':
                mutated_template = mutator.mutate(template_content, mutation_type_id)
                app.logger.info(f'变异成功: {mutation_type_id}')
            else:
                mutated_template = template_content
                app.logger.info('未执行变异')
        except Exception as e:
            app.logger.error(f'执行变异失败: {str(e)}')
            return jsonify({
                "status": "error",
                "message": f"执行变异失败: {str(e)}"
            }), 500
        
        # 运行测试
        app.logger.info('开始运行测试')
        try:
            result = runner.run_test(mutated_template, variables)
            app.logger.info('测试运行成功')
        except Exception as e:
            app.logger.error(f'测试运行失败: {str(e)}')
            # 增强错误信息输出
            error_msg = f'测试运行失败: {str(e)}'
            if '404' in str(e):
                error_msg += '。可能是API基础URL不正确，请检查API基础URL是否有效。'
            if 'invalid_api_key' in str(e).lower():
                error_msg += '。API密钥无效，请检查API密钥是否正确。'
            return jsonify({
                "status": "error",
                "message": error_msg
            }), 500
        
        # 保存结果
        test_results.append(result)
        
        # 分析结果
        analyzer = ResultAnalyzer()
        analysis = analyzer.analyze([result])
        
        return jsonify({
            "status": "success",
            "result": result,
            "details": result,
            "analysis": analysis
        })
    except json.JSONDecodeError as e:
        # 处理JSON解析错误
        return jsonify({
            "status": "error",
            "message": f"JSON解析错误: {str(e)}"
        }), 400
    except Exception as e:
        # 返回其他错误信息
        return jsonify({
            "status": "error",
            "message": f"测试执行失败: {str(e)}"
        }), 500


@app.route('/analyze_results')
def analyze_results():
    """
    分析结果
    """
    global test_results
    
    if not test_results:
        return jsonify({
            "status": "error",
            "message": "没有测试结果可供分析"
        })
    
    # 初始化分析器
    analyzer = ResultAnalyzer()
    
    # 分析结果
    report = analyzer.analyze(test_results)
    
    return jsonify({
        "status": "success",
        "report": report
    })


@app.route('/clear_results')
def clear_results():
    """
    清除测试结果
    """
    global test_results
    test_results = []
    return jsonify({
        "status": "success",
        "message": "测试结果已清除"
    })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)