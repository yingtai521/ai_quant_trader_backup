import ast
import inspect

def analyze_strategy_file(filename):
    """分析策略文件，提取所有交易逻辑"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
    except:
        with open(filename, 'r') as f:
            content = f.read()
    
    # 解析Python代码
    tree = ast.parse(content)
    
    print("🔍 策略文件分析结果:")
    print("=" * 50)
    
    # 提取函数定义
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)]
    
    print(f"\n📋 发现 {len(functions)} 个函数:")
    for func in functions:
        print(f"  - {func.name}")
    
    # 提取变量赋值
    variables = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    try:
                        # 获取变量名和值
                        var_name = target.id
                        # 尝试获取字面值
                        if isinstance(node.value, ast.Num):
                            var_value = node.value.n
                        elif isinstance(node.value, ast.Str):
                            var_value = node.value.s
                        elif isinstance(node.value, ast.NameConstant):
                            var_value = node.value.value
                        elif isinstance(node.value, ast.List):
                            var_value = [elt.value for elt in node.value.elts if hasattr(elt, 'value')]
                        else:
                            var_value = "复杂表达式"
                        
                        variables[var_name] = var_value
                    except:
                        # 如果无法解析值，至少记录变量名
                        variables[target.id] = "无法解析"
    
    # 打印关键参数
    strategy_params = {}
    for var, val in variables.items():
        # 过滤出可能是策略参数的变量
        if any(keyword in var.lower() for keyword in ['threshold', 'size', 'loss', 'stop', 'profit', 'volatility', 'confidence']):
            strategy_params[var] = val
    
    print(f"\n⚙️ 策略关键参数 ({len(strategy_params)}个):")
    for var, val in strategy_params.items():
        print(f"  {var} = {val}")
    
    # 提取开仓条件相关的代码
    print(f"\n🔍 开仓条件相关代码:")
    for node in ast.walk(tree):
        if isinstance(node, ast.If):
            # 尝试提取条件表达式
            try:
                condition_code = ast.unparse(node.test)
                if any(keyword in condition_code for keyword in ['volatility', 'confidence', 'orderbook', 'score']):
                    print(f"  - {condition_code[:100]}...")
            except:
                pass

# 分析策略文件
analyze_strategy_file("fixed_multi_coin_strategy_enhanced.py")
