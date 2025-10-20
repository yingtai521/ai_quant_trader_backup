import ast
import inspect

def analyze_strategy_file(filename):
    """分析策略文件，提取所有交易逻辑"""
    with open(filename, 'r') as f:
        content = f.read()
    
    # 解析Python代码
    tree = ast.parse(content)
    
    print("🔍 策略文件分析结果:")
    print("=" * 50)
    
    # 提取函数定义
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)]
    
    for func in functions:
        print(f"\n📋 函数: {func.name}")
        
        # 提取函数中的条件判断
        conditions = []
        for node in ast.walk(func):
            if isinstance(node, ast.If):
                condition = ast.unparse(node.test)
                conditions.append(condition)
        
        if conditions:
            print("  条件判断:")
            for cond in conditions[:5]:  # 只显示前5个
                print(f"    - {cond}")
    
    # 提取变量赋值
    variables = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    try:
                        value = ast.unparse(node.value)
                        variables[target.id] = value
                    except:
                        pass
    
    print(f"\n⚙️ 关键参数:")
    for var, val in list(variables.items())[:10]:  # 只显示前10个
        print(f"  {var} = {val}")

# 分析策略文件
analyze_strategy_file("fixed_multi_coin_strategy_enhanced.py")
