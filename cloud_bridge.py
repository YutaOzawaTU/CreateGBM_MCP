"""
Cloudflare Workers APIブリッジ（Node.js不要版）
国土交通省MCPサーバーと同様のアーキテクチャで、PythonからWorkers APIを直接呼び出します。
"""
from mcp.server.fastmcp import FastMCP
import httpx
import json
from typing import List, Dict, Any, Optional

# Cloudflare Workers APIのURL
WORKER_URL = "https://japanese-history-mcp.creategbm-japanese-history-map.workers.dev"

mcp = FastMCP("japanese_history_api")

def call_worker_tool(tool_name: str, arguments: dict = None) -> Any:
    """
    Workers APIを呼び出すヘルパー関数

    Args:
        tool_name: 実行するツール名
        arguments: ツールに渡す引数

    Returns:
        ツールの実行結果

    Raises:
        Exception: API呼び出しエラー時
    """
    if arguments is None:
        arguments = {}

    try:
        response = httpx.post(
            WORKER_URL,
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": tool_name,
                    "arguments": arguments
                }
            },
            timeout=10.0
        )
        response.raise_for_status()

        data = response.json()

        # エラーレスポンスのチェック
        if "error" in data:
            raise Exception(f"API Error: {data['error']['message']}")

        # MCPレスポンスからテキストコンテンツを抽出してJSONパース
        content_text = data["result"]["content"][0]["text"]
        return json.loads(content_text)

    except httpx.HTTPError as e:
        raise Exception(f"HTTP Error: {str(e)}")
    except json.JSONDecodeError as e:
        raise Exception(f"JSON Parse Error: {str(e)}")
    except Exception as e:
        raise Exception(f"Unexpected Error: {str(e)}")


@mcp.tool()
def list_cities() -> List[Dict[str, str]]:
    """
    登録されている都市（県庁所在地など）の一覧を返します。
    """
    return call_worker_tool("list_cities")


@mcp.tool()
def list_sites_in_city(city_code: str) -> List[Dict[str, Any]]:
    """
    指定した都市コード（例: 'fukuoka'）にある史跡の一覧を返します。

    Args:
        city_code: 都市コード（例: "fukuoka", "kofu"）
    """
    return call_worker_tool("list_sites_in_city", {"city_code": city_code})


@mcp.tool()
def search_sites(keyword: str) -> List[Dict[str, Any]]:
    """
    キーワードで史跡を検索します。
    史跡名、説明文、キーワード、タグを対象に検索します。

    Args:
        keyword: 検索キーワード
    """
    return call_worker_tool("search_sites", {"keyword": keyword})


@mcp.tool()
def get_site_detail(site_id: str) -> Optional[Dict[str, Any]]:
    """
    指定した史跡IDの詳細情報を取得します。
    詳細な解説文や位置情報を含みます。

    Args:
        site_id: 史跡ID（例: "fukuoka_temmangu"）
    """
    result = call_worker_tool("get_site_detail", {"site_id": site_id})

    # エラーメッセージの場合はNoneを返す
    if isinstance(result, str) and "見つかりませんでした" in result:
        return None

    return result


if __name__ == "__main__":
    mcp.run()
