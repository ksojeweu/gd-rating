"""Первой записью нового игрока ставит ту, чьё видео выложено позже всех (остальные остаются по сложности).
Даты видео берутся так же, как в cbd-stale.py (YOUTUBE_API_KEY или без ключа), с тем же кешем levelcache.json.
Если ни у одной записи игрока дату узнать не удалось, порядок не меняется."""
import importlib

stale = importlib.import_module("cbd-stale")   # дефис в имени: обычный import не подходит


def reorder(players):
    """players: {ключ: {"records": [[название, процент, ссылка], ...], "level_ids": [...]}}, меняется на месте."""
    ids = [v for info in players.values() for r in info.get("records", []) if (v := stale.yt_id(r[2]))]
    if not ids:
        return
    try:
        stale.load_cache()
        dates = stale.fill_video_dates(ids)
        stale.save_cache()
    except Exception as error:
        print(f"ВНИМАНИЕ: не удалось узнать даты видео ({error}), порядок записей не меняю")
        return

    for info in players.values():
        records = info.get("records", [])
        dated = [(dates[v], i) for i, r in enumerate(records) if (v := stale.yt_id(r[2])) and dates.get(v)]
        if not dated:
            continue
        newest = max(dated, key=lambda d: d[0])[1]
        # level_ids идут в том же порядке, что и records: переставляем вместе
        for items in (records, info.get("level_ids") or []):
            if newest < len(items):
                items.insert(0, items.pop(newest))
