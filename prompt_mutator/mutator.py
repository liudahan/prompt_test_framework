#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Prompt变异功能模块
"""

import random
import re
import string


class PromptMutator:
    """
    Prompt变异器，用于对Prompt进行各种变异操作
    """
    
    def __init__(self):
        pass
    
    def mutate(self, prompt_template, mutation_type="rewording"):
        """
        对Prompt模板进行变异
        
        Args:
            prompt_template (dict): Prompt模板
            mutation_type (str): 变异类型
                - rewording: 改变措辞
                - reordering: 改变顺序
                - expansion: 扩展内容
                - reduction: 简化内容
                - random_deletion: 随机删除
                - random_insertion: 随机插入
                - synonym_replacement: 同义词替换增强版
                - random_swap: 随机交换词语
                - grammar_variation: 语法变化
        
        Returns:
            dict: 变异后的Prompt模板
        """
        if mutation_type == "rewording":
            return self._rewording(prompt_template)
        elif mutation_type == "reordering":
            return self._reordering(prompt_template)
        elif mutation_type == "expansion":
            return self._expansion(prompt_template)
        elif mutation_type == "reduction":
            return self._reduction(prompt_template)
        elif mutation_type == "random_deletion":
            return self._random_deletion(prompt_template)
        elif mutation_type == "random_insertion":
            return self._random_insertion(prompt_template)
        elif mutation_type == "synonym_replacement":
            return self._synonym_replacement(prompt_template)
        elif mutation_type == "random_swap":
            return self._random_swap(prompt_template)
        elif mutation_type == "grammar_variation":
            return self._grammar_variation(prompt_template)
        else:
            raise ValueError(f"不支持的变异类型: {mutation_type}")
    
    def _rewording(self, prompt_template):
        """
        改变措辞的变异实现（使用同义词替换）
        """
        # 同义词词典（实际应用中可以从外部文件或数据库加载）
        synonyms = {
            "好": ["优秀", "出色", "卓越"],
            "坏": ["糟糕", "恶劣", "差劲"],
            "大": ["巨大", "庞大", "宏大"],
            "小": ["微小", "细小", "迷你"]
        }
        
        mutated_template = prompt_template.copy()
        prompt = mutated_template["prompt"]
        
        # 简单的同义词替换
        for word, syn_list in synonyms.items():
            if word in prompt:
                # 随机选择一个同义词替换
                replacement = random.choice(syn_list)
                prompt = prompt.replace(word, replacement)
        
        mutated_template["prompt"] = prompt
        return mutated_template
    
    def _reordering(self, prompt_template):
        """
        改变顺序的变异实现（句子级重排序）
        """
        mutated_template = prompt_template.copy()
        prompt = mutated_template["prompt"]
        
        # 按句子分割（以句号、问号、感叹号为分隔符）
        sentences = re.split(r'[。！？]', prompt)
        # 过滤掉空句子
        sentences = [s for s in sentences if s.strip()]
        
        # 随机打乱句子顺序
        random.shuffle(sentences)
        
        # 重新组合句子
        reordered_prompt = "。".join(sentences) + "。"
        
        mutated_template["prompt"] = reordered_prompt
        return mutated_template
    
    def _expansion(self, prompt_template):
        """
        扩展内容的变异实现（添加详细说明）
        """
        # 扩展说明模板
        expansions = [
            "请仔细考虑以下因素：",
            "在分析时，请注意以下几点：",
            "请基于以下上下文进行判断："
        ]
        
        mutated_template = prompt_template.copy()
        prompt = mutated_template["prompt"]
        
        # 随机选择一个扩展说明并添加到prompt开头
        expansion = random.choice(expansions)
        mutated_template["prompt"] = expansion + "\n" + prompt
        
        return mutated_template
    
    def _reduction(self, prompt_template):
        """
        简化内容的变异实现（删除冗余信息）
        """
        mutated_template = prompt_template.copy()
        prompt = mutated_template["prompt"]
        
        # 删除冗余的说明性文字（简化版实现）
        # 这里只是一个示例，实际应用中可以使用更复杂的规则
        redundant_phrases = ["请注意", "非常重要的是", "关键在于"]
        
        for phrase in redundant_phrases:
            prompt = prompt.replace(phrase, "")
        
        # 删除多余的空格
        prompt = re.sub(r'\s+', ' ', prompt).strip()
        
        mutated_template["prompt"] = prompt
        return mutated_template
    
    def _random_deletion(self, prompt_template):
        """
        随机删除的变异实现（随机删除部分字符）
        """
        mutated_template = prompt_template.copy()
        prompt = mutated_template["prompt"]
        
        # 确保Prompt长度大于1
        if len(prompt) <= 1:
            return mutated_template
        
        # 随机决定删除的字符比例（10%-30%）
        deletion_ratio = random.uniform(0.1, 0.3)
        chars_to_delete = int(len(prompt) * deletion_ratio)
        
        # 随机选择要删除的字符位置
        indices_to_delete = set(random.sample(range(len(prompt)), chars_to_delete))
        
        # 构建新的Prompt
        new_prompt = ''.join([char for i, char in enumerate(prompt) if i not in indices_to_delete])
        
        mutated_template["prompt"] = new_prompt
        return mutated_template
    
    def _random_insertion(self, prompt_template):
        """
        随机插入的变异实现（随机插入一些字符）
        """
        mutated_template = prompt_template.copy()
        prompt = mutated_template["prompt"]
        
        # 随机决定插入的字符比例（10%-30%）
        insertion_ratio = random.uniform(0.1, 0.3)
        chars_to_insert = int(len(prompt) * insertion_ratio)
        
        # 生成随机字符（字母、数字、空格和标点符号）
        random_chars = ''.join(random.choices(string.ascii_letters + string.digits + ' .,!?', k=chars_to_insert))
        
        # 随机选择插入位置
        insertion_positions = sorted(random.sample(range(len(prompt) + 1), chars_to_insert))
        
        # 构建新的Prompt
        new_prompt = list(prompt)
        for i, pos in enumerate(insertion_positions):
            new_prompt.insert(pos, random_chars[i])
        new_prompt = ''.join(new_prompt)
        
        mutated_template["prompt"] = new_prompt
        return mutated_template
    
    def _synonym_replacement(self, prompt_template):
        """
        同义词替换增强版的变异实现
        比基本的rewording更全面，支持更多词汇和语境
        """
        mutated_template = prompt_template.copy()
        prompt = mutated_template["prompt"]
        
        # 扩展的同义词词典
        synonyms = {
            "好": ["优秀", "出色", "卓越", "良好", "优异", "杰出"],
            "坏": ["糟糕", "恶劣", "差劲", "不良", "低劣", "拙劣"],
            "大": ["巨大", "庞大", "宏大", "大型", "巨型", "硕大"],
            "小": ["微小", "细小", "迷你", "小型", "袖珍", "渺小"],
            "重要": ["关键", "核心", "主要", "首要", "紧要", "重大"],
            "分析": ["剖析", "解析", "研判", "研究", "探讨", "解读"],
            "提供": ["给予", "供给", "供应", "呈献", "奉献", "献出"],
            "创建": ["建立", "创立", "创建", "缔造", "创设", "组建"],
            "评估": ["评价", "评定", "评估", "估量", "判断", "考量"],
            "改进": ["改善", "优化", "提升", "增强", "改良", "完善"]
        }
        
        # 进行同义词替换
        for word, syn_list in synonyms.items():
            # 使用正则表达式匹配整个单词，避免部分替换
            pattern = r'\b' + re.escape(word) + r'\b'
            if re.search(pattern, prompt):
                replacement = random.choice(syn_list)
                prompt = re.sub(pattern, replacement, prompt)
        
        mutated_template["prompt"] = prompt
        return mutated_template
    
    def _random_swap(self, prompt_template):
        """
        随机交换词语位置的变异实现
        """
        mutated_template = prompt_template.copy()
        prompt = mutated_template["prompt"]
        
        # 分词（简单按空格分割）
        words = prompt.split()
        
        # 如果只有一个词或没有词，直接返回
        if len(words) <= 1:
            return mutated_template
        
        # 随机选择两个不同的位置进行交换
        idx1, idx2 = random.sample(range(len(words)), 2)
        words[idx1], words[idx2] = words[idx2], words[idx1]
        
        # 重新组合词语
        new_prompt = ' '.join(words)
        
        mutated_template["prompt"] = new_prompt
        return mutated_template
    
    def _grammar_variation(self, prompt_template):
        """
        语法变化的变异实现（主动语态变被动语态）
        """
        mutated_template = prompt_template.copy()
        prompt = mutated_template["prompt"]
        
        # 简单的主动语态变被动语态规则（仅作示例）
        # 寻找 "主语 + 动词 + 宾语" 结构
        patterns = [
            # 例如: "你需要分析数据" -> "数据需要被你分析"
            (r'(.*?)需要(.*?)([\w\s]+)', r'\3需要被\1\2'),
            # 例如: "我们应该改进方法" -> "方法应该被我们改进"
            (r'(.*?)应该(.*?)([\w\s]+)', r'\3应该被\1\2'),
            # 例如: "我将创建一个新模型" -> "一个新模型将被我创建"
            (r'(.*?)将(.*?)([\w\s]+)', r'\3将被\1\2')
        ]
        
        # 应用语法变化规则
        for pattern, replacement in patterns:
            if re.search(pattern, prompt):
                prompt = re.sub(pattern, replacement, prompt)
                # 只应用第一个匹配的规则
                break
        
        mutated_template["prompt"] = prompt
        return mutated_template