# このファイルは Semgrep が読み取る見本です。
# ruleid: project-reader-required-py
all_projects = Project.objects.all()
# ok: project-reader-required-py
projects = visible_projects(organization, viewer)

operations = [
    # ruleid: concurrent-index-operation
    migrations.AddIndex(model_name="project", index=index),
    # ruleid: concurrent-index-operation
    migrations.RemoveIndex(model_name="project", name="old_idx"),
    # ok: concurrent-index-operation
    AddIndexConcurrently(model_name="project", index=index),
    # ok: concurrent-index-operation
    RemoveIndexConcurrently(model_name="project", name="old_idx"),
]
