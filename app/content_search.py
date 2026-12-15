"""Fresh Search Filter adapter. Linda DB is the authoritative planner source."""
from .db import rows

PAGE_SIZE = 30

def literal_like(q):
    return "%" + q.replace("!", "!!").replace("%", "!%").replace("_", "!_") + "%"

def search_content(uid, pid, view, q, page, suggestions=False):
    if view not in ("all", "posts", "articles", "approval"):
        view = "all"
    limit = 5 if suggestions else PAGE_SIZE
    offset = 0 if suggestions else (max(1, page) - 1) * limit
    result = {"posts": [], "articles": [], "posts_count": 0, "articles_count": 0, "has_more": False}
    for kind, alias, table in (("posts", "p", "posts"), ("articles", "b", "blog_posts")):
        if (view == "articles" and kind == "posts") or (view == "posts" and kind == "articles"):
            continue
        params = {"uid": uid, "pattern": literal_like(q), "limit": limit+1 if suggestions else limit, "offset": offset}
        where = f" FROM {table} {alias} JOIN projects pr ON pr.id={alias}.project_id WHERE (pr.user_id=:uid OR EXISTS (SELECT 1 FROM project_members pm WHERE pm.project_id=pr.id AND pm.user_id=:uid))"
        if pid:
            where += f" AND {alias}.project_id=:pid"
            params["pid"] = pid
        if view == "approval":
            where += f" AND {alias}.status IN ('draft','ready')"
        fields = ["title", "status"] + (["platform"] if kind == "posts" else [])
        if not suggestions:
            fields += ["body", "hashtags"] if kind == "posts" else ["body", "excerpt"]
        where += " AND (" + " OR ".join(f"COALESCE({alias}.{field},'') LIKE :pattern ESCAPE '!'" for field in fields) + ")"
        if suggestions:
            columns = f"{alias}.id,{alias}.title,{alias}.status" + (",p.platform" if kind == "posts" else "")
        elif kind == "posts":
            columns = "p.*,pr.name project_name,(SELECT m.id FROM media_assets m WHERE m.post_id=p.id AND m.file_path IS NOT NULL AND m.file_path<>'' ORDER BY m.id DESC LIMIT 1) image_id,(SELECT m.kind FROM media_assets m WHERE m.post_id=p.id AND m.file_path IS NOT NULL AND m.file_path<>'' ORDER BY m.id DESC LIMIT 1) image_kind"
        else:
            columns = "b.*,pr.name project_name,COALESCE(b.featured_media_id,(SELECT m.id FROM media_assets m WHERE m.blog_post_id=b.id AND m.file_path IS NOT NULL AND m.file_path<>'' ORDER BY m.id DESC LIMIT 1)) image_id"
        order = "COALESCE(p.scheduled_at,p.created_at) DESC,p.id DESC" if kind == "posts" and not suggestions else f"{alias}.id DESC"
        found = rows("SELECT " + columns + where + " ORDER BY " + order + " LIMIT :limit OFFSET :offset", params)
        result[kind] = found[:limit]
        if suggestions:
            result["has_more"] |= len(found) > limit
        else:
            count = rows("SELECT COUNT(*) c" + where, {key:value for key,value in params.items() if key not in ("limit","offset")})[0]["c"]
            result[kind+"_count"] = int(count)
            result["has_more"] |= offset + limit < count
    return result
