import os
import subprocess
import time
from datetime import datetime

print("🚀 AI量化交易完整执行流程")
print("=" * 50)

class CompletePipeline:
    def __init__(self):
        self.steps = []
        self.results = {}
    
    def run_step(self, step_name, command, description):
        """运行单个步骤"""
        print(f"\n🔧 步骤 {len(self.steps)+1}: {step_name}")
        print(f"   {description}")
        print("   " + "="*40)
        
        start_time = time.time()
        
        try:
            # 运行命令
            result = subprocess.run(command, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                status = "✅ 成功"
                self.results[step_name] = "成功"
            else:
                status = "❌ 失败"
                self.results[step_name] = f"失败: {result.stderr}"
            
            elapsed_time = time.time() - start_time
            print(f"   {status} - 用时: {elapsed_time:.1f}秒")
            
        except Exception as e:
            print(f"   ❌ 异常: {e}")
            self.results[step_name] = f"异常: {e}"
        
        self.steps.append(step_name)
    
    def execute_complete_pipeline(self):
        """执行完整流程"""
        print("🎯 开始执行AI量化交易完整流程")
        
        # 步骤1: 收集真实数据
        self.run_step(
            "数据收集",
            "python3 real_exchange_data_collector.py",
            "从交易所获取真实历史数据"
        )
        
        # 步骤2: 大规模回测
        self.run_step(
            "大规模回测",
            "python3 large_scale_backtester.py", 
            "使用大量数据进行参数优化"
        )
        
        # 步骤3: AI优化
        self.run_step(
            "AI优化",
            "python3 ai_optimization_monitor.py",
            "使用AI分析优化结果并推荐最佳参数"
        )
        
        # 生成报告
        self.generate_report()
    
    def generate_report(self):
        """生成执行报告"""
        print(f"\n📊 执行完成报告")
        print("=" * 50)
        
        successful_steps = [step for step, result in self.results.items() if result == "成功"]
        failed_steps = [step for step, result in self.results.items() if result != "成功"]
        
        print(f"✅ 成功步骤: {len(successful_steps)}/{len(self.steps)}")
        for step in successful_steps:
            print(f"   ✓ {step}")
        
        if failed_steps:
            print(f"❌ 失败步骤: {len(failed_steps)}/{len(self.steps)}")
            for step in failed_steps:
                print(f"   ✗ {step}: {self.results[step]}")
        
        # 保存报告
        report = {
            "execution_time": datetime.now().isoformat(),
            "total_steps": len(self.steps),
            "successful_steps": len(successful_steps),
            "failed_steps": len(failed_steps),
            "detailed_results": self.results
        }
        
        with open('pipeline_execution_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n💾 详细报告已保存: pipeline_execution_report.json")
        
        if len(successful_steps) == len(self.steps):
            print("\n🎉 所有步骤执行成功! 项目已准备好进行实盘测试!")
        else:
            print("\n⚠️ 部分步骤失败，请检查并重新执行失败步骤")

if __name__ == "__main__":
    pipeline = CompletePipeline()
    pipeline.execute_complete_pipeline()
