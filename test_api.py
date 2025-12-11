import requests
import pytest

# -------------------------- 配置区（可按需修改）--------------------------
# 批量测试接口列表（支持GET/POST，可扩展更多接口）
TEST_APIS = [
    # GET接口：公开测试接口（返回单条任务数据）
    {
        "name": "查询单条任务",
        "method": "GET",
        "url": "https://jsonplaceholder.typicode.com/todos/1",
        "timeout": 10,
        "assertions": {
            "userId": 1,
            "completed": False,
            "required_fields": ["title", "id"]
        }
    },
    # GET接口：批量查询任务（带URL参数）
    {
        "name": "批量查询任务",
        "method": "GET",
        "url": "https://jsonplaceholder.typicode.com/todos",
        "params": {"userId": 1},  # URL参数：?userId=1
        "timeout": 10,
        "assertions": {
            "is_list": True,
            "min_length": 1,
            "all_userId": 1
        }
    },
    # POST接口：创建新任务（带JSON请求体）
    {
        "name": "创建新任务",
        "method": "POST",
        "url": "https://jsonplaceholder.typicode.com/todos",
        "json": {
            "userId": 1,
            "title": "测试创建任务",
            "completed": False
        },
        "timeout": 10,
        "assertions": {
            "title": "测试创建任务",
            "required_fields": ["id", "userId"]
        }
    }
]

# -------------------------- 核心测试逻辑 --------------------------
@pytest.mark.parametrize("api_info", TEST_APIS, ids=[api["name"] for api in TEST_APIS])
def test_api_case(api_info):
    """
    单接口测试用例（pytest参数化，自动遍历所有接口配置）
    :param api_info: 接口配置信息（含name/method/url/assertions等）
    """
    api_name = api_info["name"]
    method = api_info["method"].upper()
    url = api_info["url"]
    timeout = api_info.get("timeout", 10)
    assertions = api_info.get("assertions", {})

    print(f"\n=== 开始测试：{api_name} ===")
    print(f"接口地址：{url} | 请求方式：{method}")

    # 发送请求
    try:
        if method == "GET":
            response = requests.get(
                url,
                params=api_info.get("params", {}),
                timeout=timeout
            )
        elif method == "POST":
            response = requests.post(
                url,
                json=api_info.get("json", {}),
                timeout=timeout
            )
        else:
            pytest.fail(f"不支持的请求方式：{method}")

        # 基础信息打印
        print(f"响应状态码：{response.status_code}")
        print(f"响应耗时：{response.elapsed.total_seconds():.2f}秒")
        response_json = response.json()
        print(f"响应数据：{response_json}")

        # 1. 验证状态码
        assert 200 <= response.status_code < 300, \
            f"状态码错误（预期2xx，实际{response.status_code}）"

        # 2. 按配置执行断言
        # 验证字段值匹配
        for key, expected in assertions.items():
            if key not in ["required_fields", "is_list", "min_length", "all_userId"]:
                assert response_json.get(key) == expected, \
                    f"{key}不匹配（预期{expected}，实际{response_json.get(key)}）"
        
        # 验证必填字段存在
        for field in assertions.get("required_fields", []):
            assert field in response_json, f"响应缺少必填字段：{field}"
        
        # 验证是否为列表
        if assertions.get("is_list"):
            assert isinstance(response_json, list), f"响应应为列表格式（实际{type(response_json)}）"
        
        # 验证列表最小长度
        if "min_length" in assertions and isinstance(response_json, list):
            assert len(response_json) >= assertions["min_length"], \
                f"列表长度不足（预期≥{assertions['min_length']}，实际{len(response_json)}）"
        
        # 验证列表所有元素的userId
        if "all_userId" in assertions and isinstance(response_json, list):
            all_match = all(item.get("userId") == assertions["all_userId"] for item in response_json)
            assert all_match, f"存在userId不等于{assertions['all_userId']}的元素"

        print(f"=== 测试通过：{api_name} ===\n")

    except AssertionError as assert_err:
        print(f"=== 测试失败：{api_name} ===")
        print(f"失败原因：{str(assert_err)}")
        raise  # 抛出异常，让pytest记录失败
    except Exception as e:
        print(f"=== 测试异常：{api_name} ===")
        print(f"异常原因：{str(e)}")
        pytest.fail(f"接口测试异常：{str(e)}")

# -------------------------- 兼容直接运行（非pytest模式）--------------------------
def run_all_tests():
    """执行所有接口测试用例（支持python test_api.py直接运行）"""
    print("=" * 50)
    print("开始执行批量接口测试（直接运行模式）")
    print("=" * 50)

    total = len(TEST_APIS)
    passed = 0
    failed = 0

    for api in TEST_APIS:
        try:
            test_api_case(api)
            passed += 1
        except Exception:
            failed += 1

    # 输出汇总
    print("=" * 50)
    print("批量接口测试完成")
    print(f"总用例数：{total} | 通过：{passed} | 失败：{failed}")
    print(f"通过率：{passed/total*100:.1f}%")
    print("=" * 50)

if __name__ == "__main__":
    run_all_tests()