"""現在の設定だけを使って、共有リンクごとの表示用データを作り直す。"""

from collections.abc import Mapping


def rebuild_displays(
    active_links: Mapping[tuple[str, str], str],
    permissions: Mapping[tuple[str, str], frozenset[str]],
    documents: Mapping[str, Mapping[str, str]],
) -> dict[tuple[str, str], tuple[str, ...]]:
    """有効なリンク全件の新しい一覧を返す。許可を確認できないときは空にする。"""
    displays = {}
    for (space, link), group in active_links.items():
        # 同じ組の名前や資料番号を使っていても、別の教室の設定は使わない。
        allowed = permissions.get((space, group), frozenset())
        titles = documents.get(space, {})
        displays[space, link] = tuple(
            title for number, title in titles.items() if number in allowed
        )
    return displays
