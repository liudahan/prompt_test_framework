#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试执行器模块
"""

import json
import os
from typing import List, Dict

# 支持的API类型
SUPPORTED_API_TYPES = ["dashscope", "openai", "DeepSeek", "deepseek-r1"]


class TestRunner:
    """
    测试执行器，用于执行Prompt测试
    """
    
    def __init__(self, api_key=None, api_base=None, api_type="dashscope"):
        """
        初始化测试执行器
        
        Args:
            api_key (str): 大模型API密钥
            api_base (str): 大模型API基础URL
            api_type (str): 大模型API类型，支持: dashscope, openai, DeepSeek, deepseek-r1
        """
        if api_type not in SUPPORTED_API_TYPES:
            raise ValueError(f"不支持的API类型: {api_type}，支持的类型: {SUPPORTED_API_TYPES}")
        
        self.api_key = api_key
        self.api_base = api_base
        # 统一API类型为内部使用的格式
        self.api_type = "DeepSeek" if api_type == "deepseek-r1" else api_type
    
    def run_test(self, prompt_template: Dict, variables: Dict) -> Dict:
        """
        执行单个Prompt测试
        
        Args:
            prompt_template (Dict): Prompt模板
            variables (Dict): 变量值
        
        Returns:
            Dict: 测试结果
        """
        # 构造Prompt
        prompt = self._construct_prompt(prompt_template, variables)
        
        # 调用大模型API获取响应
        try:
            response = self._call_llm_api(prompt)
            status = "success"
        except Exception as e:
            # 确保错误信息不嵌套
            error_msg = str(e)
            if "API调用失败:" in error_msg:
                response = error_msg  # 已经是格式化过的错误信息
            else:
                response = f"API调用失败: {error_msg}"
            status = "error"
        
        # 返回测试结果
        return {
            "prompt_template": prompt_template,
            "variables": variables,
            "prompt": prompt,
            "response": response,
            "status": status
        }
    
    def _construct_prompt(self, prompt_template: Dict, variables: Dict) -> str:
        """
        根据模板和变量构造Prompt
        
        Args:
            prompt_template (Dict): Prompt模板
            variables (Dict): 变量值
        
        Returns:
            str: 构造好的Prompt
        """
        prompt = prompt_template["prompt"]
        for key, value in variables.items():
            prompt = prompt.replace(f"{{{key}}}", str(value))
        return prompt
    
    def _call_llm_api(self, prompt: str) -> str:
        """
        调用大模型API获取响应
        
        Args:
            prompt (str): 构造好的Prompt
        
        Returns:
            str: 模型响应
        """
        # 如果没有配置API密钥，则返回模拟响应
        if not self.api_key:
            return f"这是对Prompt '{prompt[:50]}...' 的模拟响应"
        
        try:
            if self.api_type == "dashscope":
                # 导入dashscope库
                try:
                    import dashscope
                except ImportError:
                    raise Exception("请安装dashscope库: pip install dashscope")
                
                # 配置API密钥
                dashscope.api_key = self.api_key
                
                # 调用通义千问API
                response = dashscope.Generation.call(
                    model='qwen-plus',
                    prompt=prompt,
                    max_tokens=1000,
                    temperature=0.8
                )
                
                # 检查响应状态
                if response.status_code == 200:
                    return response.output.text
                else:
                    error_msg = response.message
                    if '404' in str(response.status_code):
                        raise Exception(f"API调用失败: 请求的资源不存在 (404). 可能是API基础URL不正确，请检查配置")
                    elif 'invalid_api_key' in error_msg.lower() or 'incorrect_api_key' in error_msg.lower():
                        raise Exception(f"API调用失败: API密钥无效，请检查API密钥是否正确")
                    else:
                        raise Exception(f"API调用失败: {error_msg}")
            elif self.api_type == "openai":
                # 导入openai库
                try:
                    import openai
                except ImportError:
                    raise Exception("请安装openai库: pip install openai")
                
                # 配置API密钥和基础URL
                openai.api_key = self.api_key
                if self.api_base:
                    openai.api_base = self.api_base
                
                # 调用OpenAI API
                try:
                    response = openai.ChatCompletion.create(
                        model="gpt-3.5-turbo",
                        messages=[
                            {"role": "system", "content": "You are a helpful assistant."},
                            {"role": "user", "content": prompt}
                        ],
                        max_tokens=1000,
                        temperature=0.8
                    )
                    # 检查choices列表是否存在且非空
                    if 'choices' not in response or not response['choices']:
                        raise Exception("API调用成功，但未返回有效结果")
                    return response['choices'][0]['message']['content']
                # 对于DeepSeek，我们捕获所有OpenAI相关异常但重写错误信息
                except Exception as e:
                    error_msg = str(e)
                    if '404' in error_msg:
                        raise Exception(f"DeepSeek API调用失败: 请求的资源不存在 (404). 可能是API基础URL不正确，请检查: {self.api_base}")
                    elif 'invalid_api_key' in error_msg.lower() or 'incorrect_api_key' in error_msg.lower():
                        raise Exception(f"DeepSeek API调用失败: API密钥无效，请检查API密钥是否正确")
                    else:
                        # 移除错误信息中对OpenAI的提及
                        deepseek_error_msg = error_msg.replace('openai', 'DeepSeek')
                        raise Exception(f"DeepSeek API调用失败: {deepseek_error_msg}")
            elif self.api_type == "DeepSeek":
                # 导入openai库，因为DeepSeek提供OpenAI兼容API
                try:
                    from openai import OpenAI
                except ImportError:
                    raise Exception("请安装openai库: pip install openai")
                
                # 创建OpenAI客户端
                client = OpenAI(
                    api_key=self.api_key,
                    base_url=self.api_base.strip('`') if self.api_base else "https://api.deepseek.com/v1"
                )
                
                # 调用DeepSeek API (兼容OpenAI接口)
                try:
                    response = client.chat.completions.create(
                        model="deepseek-r1",
                        messages=[
                            {"role": "system", "content": "你是一个 helpful assistant."},
                            {"role": "user", "content": prompt}
                        ],
                        max_tokens=1000,
                        temperature=0.8
                    )
                    # 检查choices列表是否存在且非空
                    if not response.choices:
                        raise Exception("API调用成功，但未返回有效结果")
                    return response.choices[0].message.content
                except Exception as e:
                    error_msg = str(e)
                    if '404' in error_msg:
                        raise Exception(f"API调用失败: 请求的资源不存在 (404). 可能是API基础URL不正确，请检查: {self.api_base}")
                    elif 'invalid_api_key' in error_msg.lower() or 'incorrect_api_key' in error_msg.lower():
                        raise Exception(f"API调用失败: API密钥无效，请检查API密钥是否正确")
                    else:
                        raise Exception(f"API调用失败: {error_msg}")
            else:
                raise ValueError(f"不支持的API类型: {self.api_type}")
        except Exception as e:
            # 捕获所有API调用相关的异常
            if "API调用失败:" in str(e):
                raise
            else:
                raise Exception(f"API调用失败: {str(e)}")