#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
结果分析器模块
"""

import json
from typing import List, Dict


class ResultAnalyzer:
    """
    结果分析器，用于分析Prompt测试结果
    """
    
    def __init__(self):
        pass
    
    def analyze(self, test_results: List[Dict]) -> Dict:
        """
        分析测试结果
        
        Args:
            test_results (List[Dict]): 测试结果列表
        
        Returns:
            Dict: 分析报告
        """
        # 基础分析
        report = {
            "total_tests": len(test_results),
            "success_rate": self._calculate_success_rate(test_results),
            "average_response_length": self._calculate_average_response_length(test_results),
            "test_results": test_results,
            
            # 按变异类型分析
            "mutation_type_analysis": self._analyze_by_mutation_type(test_results),
            
            # 按模板分析
            "template_analysis": self._analyze_by_template(test_results),
            
            # 错误分析
            "error_analysis": self._analyze_errors(test_results),
            
            # 响应时间分析
            "response_time_analysis": self._analyze_response_time(test_results),
            
            # 变异策略效果比较
            "mutation_strategy_comparison": self._compare_mutation_strategies(test_results),
            
            # 错误趋势分析
            "error_trend_analysis": self._analyze_error_trends(test_results),
            
            # 置信度分析
            "confidence_analysis": self._analyze_confidence(test_results)
        }
        return report
    
    def _analyze_by_mutation_type(self, test_results: List[Dict]) -> Dict:
        """
        按变异类型分析测试结果
        
        Args:
            test_results (List[Dict]): 测试结果列表
        
        Returns:
            Dict: 按变异类型分析的报告
        """
        if not test_results:
            return {}
        
        mutation_types = {result["prompt_template"].get("mutation_type", "unknown") for result in test_results}
        analysis = {}
        
        for mutation_type in mutation_types:
            type_results = [result for result in test_results if result["prompt_template"].get("mutation_type") == mutation_type]
            
            analysis[mutation_type] = {
                "count": len(type_results),
                "success_rate": self._calculate_success_rate(type_results),
                "average_response_length": self._calculate_average_response_length(type_results)
            }
        
        return analysis
    
    def _analyze_by_template(self, test_results: List[Dict]) -> Dict:
        """
        按模板分析测试结果
        
        Args:
            test_results (List[Dict]): 测试结果列表
        
        Returns:
            Dict: 按模板分析的报告
        """
        if not test_results:
            return {}
        
        templates = {result["prompt_template"].get("id", "unknown") for result in test_results}
        analysis = {}
        
        for template_id in templates:
            template_results = [result for result in test_results if result["prompt_template"].get("id") == template_id]
            
            if template_results:
                template_name = template_results[0]["prompt_template"].get("name", "未知模板")
            else:
                template_name = "未知模板"
                
            analysis[template_id] = {
                "count": len(template_results),
                "success_rate": self._calculate_success_rate(template_results),
                "average_response_length": self._calculate_average_response_length(template_results),
                "template_name": template_name
            }
        
        return analysis
    
    def _analyze_errors(self, test_results: List[Dict]) -> Dict:
        """
        错误分析
        
        Args:
            test_results (List[Dict]): 测试结果列表
        
        Returns:
            Dict: 错误分析报告
        """
        if not test_results:
            return {}
        
        error_results = [result for result in test_results if result.get("status") == "error"]
        
        if not error_results:
            return {"error_count": 0, "error_types": {}}
        
        # 错误类型统计
        error_types = {}
        for result in error_results:
            error_msg = result.get("response", "未知错误")
            # 提取错误类型关键词
            if "API调用失败" in error_msg:
                error_type = "API调用失败"
            elif "参数错误" in error_msg:
                error_type = "参数错误"
            elif "超时" in error_msg:
                error_type = "超时"
            else:
                error_type = "其他错误"
            
            error_types[error_type] = error_types.get(error_type, 0) + 1
        
        return {
            "error_count": len(error_results),
            "error_rate": len(error_results) / len(test_results),
            "error_types": error_types,
            "sample_errors": error_results[:3]  # 前3个错误示例
        }
    
    def _calculate_success_rate(self, test_results: List[Dict]) -> float:
        """
        计算成功率
        
        Args:
            test_results (List[Dict]): 测试结果列表
        
        Returns:
            float: 成功率
        """
        if not test_results:
            return 0.0
        
        success_count = sum(1 for result in test_results if result.get("status") == "success")
        return success_count / len(test_results)
    
    def _calculate_average_response_length(self, test_results: List[Dict]) -> float:
        """
        计算平均响应长度
        
        Args:
            test_results (List[Dict]): 测试结果列表
        
        Returns:
            float: 平均响应长度
        """
        if not test_results:
            return 0.0
        
        total_length = sum(len(result.get("response", "")) for result in test_results)
        return total_length / len(test_results)
    
    def _analyze_response_time(self, test_results: List[Dict]) -> Dict:
        """
        响应时间分析
        
        Args:
            test_results (List[Dict]): 测试结果列表
        
        Returns:
            Dict: 响应时间分析报告
        """
        if not test_results:
            return {}
        
        # 过滤掉没有响应时间的结果
        results_with_time = [result for result in test_results if "response_time" in result]
        
        if not results_with_time:
            return {
                "has_response_time_data": False,
                "message": "没有响应时间数据"
            }
        
        response_times = [result["response_time"] for result in results_with_time]
        
        return {
            "has_response_time_data": True,
            "average_response_time": sum(response_times) / len(response_times),
            "min_response_time": min(response_times),
            "max_response_time": max(response_times),
            "median_response_time": self._calculate_median(response_times),
            "p90_response_time": self._calculate_percentile(response_times, 90),
            "p95_response_time": self._calculate_percentile(response_times, 95)
        }
    
    def _compare_mutation_strategies(self, test_results: List[Dict]) -> Dict:
        """
        变异策略效果比较
        
        Args:
            test_results (List[Dict]): 测试结果列表
        
        Returns:
            Dict: 变异策略比较报告
        """
        if not test_results:
            return {}
        
        mutation_types = {result["prompt_template"].get("mutation_type", "unknown") for result in test_results}
        comparison = {}
        
        for mutation_type in mutation_types:
            type_results = [result for result in test_results if result["prompt_template"].get("mutation_type") == mutation_type]
            
            # 计算响应时间（如果有数据）
            response_times = [result["response_time"] for result in type_results if "response_time" in result]
            avg_response_time = sum(response_times) / len(response_times) if response_times else None
            
            comparison[mutation_type] = {
                "count": len(type_results),
                "success_rate": self._calculate_success_rate(type_results),
                "average_response_length": self._calculate_average_response_length(type_results),
                "average_response_time": avg_response_time,
                "success_count": sum(1 for result in type_results if result.get("status") == "success"),
                "error_count": sum(1 for result in type_results if result.get("status") == "error")
            }
        
        # 按成功率排序
        sorted_comparison = {k: v for k, v in sorted(comparison.items(), key=lambda item: item[1]["success_rate"], reverse=True)}
        
        return sorted_comparison
    
    def _analyze_error_trends(self, test_results: List[Dict]) -> Dict:
        """
        错误趋势分析
        
        Args:
            test_results (List[Dict]): 测试结果列表
        
        Returns:
            Dict: 错误趋势分析报告
        """
        if not test_results:
            return {}
        
        # 按时间戳排序
        sorted_results = sorted(test_results, key=lambda x: x.get("timestamp", 0))
        
        # 按时间窗口聚合错误
        time_windows = {}
        for result in sorted_results:
            # 假设timestamp是Unix时间戳，这里按小时聚合
            timestamp = result.get("timestamp", 0)
            hour = timestamp // 3600  # 转换为小时
            
            if hour not in time_windows:
                time_windows[hour] = {
                    "total_tests": 0,
                    "error_tests": 0
                }
            
            time_windows[hour]["total_tests"] += 1
            if result.get("status") == "error":
                time_windows[hour]["error_tests"] += 1
        
        # 计算每个时间窗口的错误率
        for hour, data in time_windows.items():
            data["error_rate"] = data["error_tests"] / data["total_tests"]
        
        return {
            "time_windows": time_windows,
            "overall_error_rate": self._calculate_error_rate(test_results)
        }
    
    def _analyze_confidence(self, test_results: List[Dict]) -> Dict:
        """
        置信度分析
        
        Args:
            test_results (List[Dict]): 测试结果列表
        
        Returns:
            Dict: 置信度分析报告
        """
        if not test_results:
            return {}
        
        # 过滤掉没有置信度数据的结果
        results_with_confidence = [result for result in test_results if "confidence_score" in result]
        
        if not results_with_confidence:
            return {
                "has_confidence_data": False,
                "message": "没有置信度数据"
            }
        
        confidence_scores = [result["confidence_score"] for result in results_with_confidence]
        
        # 按置信度区间分析
        confidence_buckets = {
            "0-20": 0,
            "21-40": 0,
            "41-60": 0,
            "61-80": 0,
            "81-100": 0
        }
        
        for score in confidence_scores:
            if score <= 20:
                confidence_buckets["0-20"] += 1
            elif score <= 40:
                confidence_buckets["21-40"] += 1
            elif score <= 60:
                confidence_buckets["41-60"] += 1
            elif score <= 80:
                confidence_buckets["61-80"] += 1
            else:
                confidence_buckets["81-100"] += 1
        
        return {
            "has_confidence_data": True,
            "average_confidence": sum(confidence_scores) / len(confidence_scores),
            "confidence_buckets": confidence_buckets,
            "correlation_with_success": self._calculate_confidence_success_correlation(results_with_confidence)
        }
    
    def _calculate_median(self, values: List[float]) -> float:
        """
        计算中位数
        
        Args:
            values (List[float]): 数值列表
        
        Returns:
            float: 中位数
        """
        sorted_values = sorted(values)
        n = len(sorted_values)
        
        if n % 2 == 0:
            return (sorted_values[n//2 - 1] + sorted_values[n//2]) / 2
        else:
            return sorted_values[n//2]
    
    def _calculate_percentile(self, values: List[float], percentile: int) -> float:
        """
        计算百分位数
        
        Args:
            values (List[float]): 数值列表
            percentile (int): 百分位数（如90、95）
        
        Returns:
            float: 百分位数
        """
        sorted_values = sorted(values)
        n = len(sorted_values)
        
        if n == 0:
            return 0.0
        
        index = int(n * percentile / 100)
        
        # 处理边界情况
        if index >= n:
            return sorted_values[-1]
        
        return sorted_values[index]
    
    def _calculate_error_rate(self, test_results: List[Dict]) -> float:
        """
        计算错误率
        
        Args:
            test_results (List[Dict]): 测试结果列表
        
        Returns:
            float: 错误率
        """
        if not test_results:
            return 0.0
        
        error_count = sum(1 for result in test_results if result.get("status") == "error")
        return error_count / len(test_results)
    
    def _calculate_confidence_success_correlation(self, results_with_confidence: List[Dict]) -> float:
        """
        计算置信度与成功的相关性
        
        Args:
            results_with_confidence (List[Dict]): 包含置信度数据的结果列表
        
        Returns:
            float: 相关性系数（0-1之间）
        """
        # 简化版实现：计算成功结果的平均置信度与失败结果的平均置信度之差
        success_results = [r for r in results_with_confidence if r.get("status") == "success"]
        error_results = [r for r in results_with_confidence if r.get("status") == "error"]
        
        if not success_results or not error_results:
            return 0.0
        
        avg_success_confidence = sum(r["confidence_score"] for r in success_results) / len(success_results)
        avg_error_confidence = sum(r["confidence_score"] for r in error_results) / len(error_results)
        
        # 归一化到0-1范围
        max_diff = 100  # 假设置信度范围是0-100
        correlation = (avg_success_confidence - avg_error_confidence) / max_diff
        
        # 确保结果在0-1之间
        return max(0, min(1, correlation))