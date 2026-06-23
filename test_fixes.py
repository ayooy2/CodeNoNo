"""
测试修复后的代码
验证关键功能是否正常工作
"""

import sys
import traceback

def test_imports():
    """测试所有模块是否能正常导入"""
    print("=" * 50)
    print("测试模块导入...")
    print("=" * 50)

    modules = [
        "emotion_system",
        "growth_system",
        "achievement_system",
        "reminder_system",
        "data_manager",
        "skin_shop",
        "festival_system",
        "random_event",
        "scene_perception",
        "performance_optimizer",
        "ai_brain",
        "chat_dialog",
        "status_panel",
        "skin_shop_dialog",
    ]

    success = 0
    failed = 0

    for module_name in modules:
        try:
            __import__(module_name)
            print(f"  ✅ {module_name}")
            success += 1
        except Exception as e:
            print(f"  ❌ {module_name}: {e}")
            failed += 1

    print(f"\n导入结果: {success} 成功, {failed} 失败")
    return failed == 0


def test_achievement_datetime():
    """测试成就系统的 datetime 修复"""
    print("\n" + "=" * 50)
    print("测试成就系统 datetime 修复...")
    print("=" * 50)

    try:
        from achievement_system import AchievementSystem
        system = AchievementSystem()

        # 这个方法之前会因为缺少 datetime 导入而崩溃
        system.check_time_achievements()
        print("  ✅ check_time_achievements() 正常工作")
        return True
    except NameError as e:
        print(f"  ❌ NameError: {e}")
        return False
    except Exception as e:
        print(f"  ❌ 其他错误: {e}")
        traceback.print_exc()
        return False


def test_emotion_system():
    """测试情绪系统"""
    print("\n" + "=" * 50)
    print("测试情绪系统...")
    print("=" * 50)

    try:
        from emotion_system import EmotionState
        emotion = EmotionState()

        # 测试获取值
        happiness = emotion.get_value("happiness")
        print(f"  ✅ 获取 happiness: {happiness}")

        # 测试设置值
        emotion.set_value("happiness", 80)
        print(f"  ✅ 设置 happiness: 80")

        # 测试互动效果
        emotion.apply_interaction("click")
        print(f"  ✅ apply_interaction('click')")

        # 测试获取状态
        state = emotion.get_state()
        print(f"  ✅ 当前状态: {state}")

        return True
    except Exception as e:
        print(f"  ❌ 错误: {e}")
        traceback.print_exc()
        return False


def test_growth_system():
    """测试成长系统"""
    print("\n" + "=" * 50)
    print("测试成长系统...")
    print("=" * 50)

    try:
        from growth_system import GrowthSystem
        growth = GrowthSystem()

        # 测试获取等级
        level = growth.get_level()
        print(f"  ✅ 当前等级: {level}")

        # 测试添加经验值
        growth.add_interaction_exp("click")
        print(f"  ✅ 添加 click 经验值")

        # 测试获取阶段
        stage = growth.get_stage_name()
        print(f"  ✅ 当前阶段: {stage}")

        return True
    except Exception as e:
        print(f"  ❌ 错误: {e}")
        traceback.print_exc()
        return False


def test_skin_shop():
    """测试皮肤商店"""
    print("\n" + "=" * 50)
    print("测试皮肤商店...")
    print("=" * 50)

    try:
        from skin_shop import SkinShop
        shop = SkinShop()

        # 测试获取金币
        coins = shop.get_coins()
        print(f"  ✅ 当前金币: {coins}")

        # 测试添加金币
        shop.add_coins(100)
        print(f"  ✅ 添加 100 金币")

        # 测试获取皮肤
        skins = shop.get_all_skins()
        print(f"  ✅ 皮肤数量: {len(skins)}")

        return True
    except Exception as e:
        print(f"  ❌ 错误: {e}")
        traceback.print_exc()
        return False


def test_achievement_system():
    """测试成就系统"""
    print("\n" + "=" * 50)
    print("测试成就系统...")
    print("=" * 50)

    try:
        from achievement_system import AchievementSystem
        system = AchievementSystem()

        # 测试获取成就
        achievements = system.get_all_achievements()
        print(f"  ✅ 成就数量: {len(achievements)}")

        # 测试更新统计
        system.increment_stat("total_clicks")
        print(f"  ✅ 更新统计: total_clicks")

        # 测试检查时间成就（之前会崩溃）
        system.check_time_achievements()
        print(f"  ✅ 检查时间成就")

        # 测试获取进度
        progress = system.get_progress()
        print(f"  ✅ 成就进度: {progress['unlocked']}/{progress['total']}")

        return True
    except Exception as e:
        print(f"  ❌ 错误: {e}")
        traceback.print_exc()
        return False


def main():
    """运行所有测试"""
    print("\n" + "🐱" * 25)
    print("  CodeNoNo 修复验证测试")
    print("🐱" * 25 + "\n")

    results = []

    # 运行测试
    results.append(("模块导入", test_imports()))
    results.append(("成就系统 datetime", test_achievement_datetime()))
    results.append(("情绪系统", test_emotion_system()))
    results.append(("成长系统", test_growth_system()))
    results.append(("皮肤商店", test_skin_shop()))
    results.append(("成就系统", test_achievement_system()))

    # 汇总结果
    print("\n" + "=" * 50)
    print("测试汇总")
    print("=" * 50)

    passed = sum(1 for _, result in results if result)
    failed = sum(1 for _, result in results if not result)

    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {status} - {name}")

    print(f"\n总计: {passed} 通过, {failed} 失败")

    if failed == 0:
        print("\n🎉 所有测试通过！修复成功！")
        print("\n现在可以运行 main.py 启动桌宠了！")
    else:
        print("\n⚠️  部分测试失败，需要进一步检查")

    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
