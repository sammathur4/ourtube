import sqlite3
import re
from datetime import datetime
from typing import List, Dict, Tuple

def save_videos_to_database(videos: List[Dict], db_path: str):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    for video in videos:
        cursor.execute("""
            INSERT OR REPLACE INTO videos VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            video["id"], video["title"], video["description"],
            video["view_count"], video["like_count"], video["comment_count"],
            video["duration"], video["published_at"], video["channel_name"],
            video["thumbnail_url"], video["tags"], video["category_id"],
            datetime.now().isoformat()
        ))

    conn.commit()
    conn.close()

def save_video_features_to_database(video_id: str, features: Tuple, db_path: str):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO video_features VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (video_id,) + features)

    conn.commit()
    conn.close()

def get_unrated_videos_from_database(limit: int, db_path: str) -> List[Dict]:
    return get_recommendation_batch(limit=limit, db_path=db_path, offset=0)

def get_recommendation_batch(limit: int, db_path: str, offset: int = 0, search_query: str = "") -> List[Dict]:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT v.id, v.title, v.description, v.view_count, v.like_count, v.comment_count, v.duration,
               v.published_at, v.channel_name, v.thumbnail_url, v.tags, v.category_id, v.created_at,
               p.liked
        FROM videos v
        LEFT JOIN preferences p ON v.id = p.video_id
    """)
    rows = cursor.fetchall()
    conn.close()

    videos = []
    for row in rows:
        videos.append({
            "id": row[0],
            "title": row[1],
            "description": row[2],
            "view_count": row[3],
            "like_count": row[4],
            "comment_count": row[5],
            "duration": row[6],
            "published_at": row[7],
            "channel_name": row[8],
            "thumbnail_url": row[9],
            "tags": row[10] or "",
            "category_id": row[11],
            "created_at": row[12],
            "liked": row[13],
            "url": f"https://www.youtube.com/watch?v={row[0]}"
        })

    search_terms = [term.lower() for term in re.split(r"\s+", (search_query or "").strip()) if term.strip()]

    def score(video: Dict) -> int:
        text = f"{video['title']} {video['description']} {video['tags']}".lower()
        score = 0

        for term in search_terms:
            if term in text:
                score += 3

        if video["view_count"] >= 1_000_000:
            score += 2
        elif video["view_count"] >= 100_000:
            score += 1

        if video["liked"] is None:
            score += 2

        return score

    ranked_videos = sorted(
        videos,
        key=lambda video: (-score(video), -video["view_count"], video["title"].lower())
    )

    if search_terms:
        ranked_videos = [video for video in ranked_videos if score(video) > 0] or ranked_videos

    return ranked_videos[offset:offset + limit]