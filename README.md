# Prompt测试框架

## 项目目标
构建一个测试不同Prompt对模型输出影响的框架

## 项目内容

- 设计Prompt模板库（分类、问答、文本生成等）
- 实现Prompt变异功能（改变措辞、顺序等）
- 自动执行测试并收集输出结果
- 分析不同Prompt对输出质量和稳定性的影响
- 生成对比报告

## 目录结构

```
prompt_test_framework/
├── README.md
├── prompt_templates/
│   ├── classification/
│   ├── qa/
│   └── text_generation/
├── prompt_mutator/
├── test_runner/
├── analyzer/
├── reports/
└── main.py
```

## 使用方法

1. 在`prompt_templates`目录中创建或修改Prompt模板
2. 运行`main.py`启动框架
3. 选择要执行的操作（运行测试、分析结果、生成报告等）
4. 查看`reports`目录中的生成报告

### 直接调用函数进行测试

您也可以直接调用main.py中的函数进行测试：

```python
from main import run_tests, analyze_results, generate_report

# 运行测试
run_tests()

# 分析结果
analyze_results()

# 生成报告
generate_report()
```

### 预期输出

运行测试后，您将看到类似以下的输出：

```
开始运行测试...
测试完成，结果已保存到 test_result.json
```

分析结果时，您将看到类似以下的输出：

```
开始分析结果...
测试总数: 1
成功率: 100.00%
平均响应长度: 42.00
结果分析完成。
```

生成报告时，您将看到类似以下的输出：

```
开始生成报告...
报告已生成并保存到 reports/report.md
```

## 扩展功能

### 集成真实的大模型API
框架现已支持集成真实的大模型API，目前实现了对通义千问API的支持。
在运行测试时，可以通过配置API密钥来调用真实的大模型。

### 添加更多Prompt模板
框架现在包含了更多类型的Prompt模板：
- 分类任务：情感分析等
- 问答任务：基于上下文的问答等
- 文本生成：故事生成等

### 实现更复杂的Prompt变异算法
Prompt变异模块现已实现更复杂的变异算法：
- 改变措辞：使用同义词替换
- 改变顺序：句子级重排序
- 扩展内容：添加详细说明
- 简化内容：删除冗余信息

### 添加Web界面以方便用户操作
框架新增了Web界面，用户可以通过浏览器更方便地操作框架。
启动Web界面后，可以在浏览器中访问 http://localhost:5000 进行操作。

## 模块实现

### Prompt变异模块
- 位置: `prompt_mutator/mutator.py`
- 功能: 实现了多种Prompt变异方法，包括改写（同义词替换）、重新排序（句子级重排序）、扩展（添加详细说明）和缩减（删除冗余信息）

### 测试执行器模块
- 位置: `test_runner/runner.py`
- 功能: 负责执行Prompt测试，与大模型API交互并收集结果

### 结果分析器模块
- 位置: `analyzer/analyzer.py`
- 功能: 分析测试结果，计算成功率和平均响应长度等指标