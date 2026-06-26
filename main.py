import os
import uuid
import asyncio
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from typing import Dict

from models.project import Project
from services.file_parser import parse_file
from pipeline.orchestrator import PipelineOrchestrator
from config import DATA_DIR, REPORTS_DIR

app = FastAPI(title="舆情分析Pipeline", version="1.0.0")
app.mount("/static", StaticFiles(directory="static"), name="static")

projects_db: Dict[str, Project] = {}
pipeline_status: Dict[str, Dict] = {}


@app.get("/", response_class=HTMLResponse)
async def index():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()


@app.post("/api/projects")
async def create_project(name: str = Form(...), background: str = Form("")):
    project_id = str(uuid.uuid4())[:8]
    project = Project(id=project_id, name=name, background=background)
    projects_db[project_id] = project
    return {"id": project_id, "project": project.model_dump()}


@app.get("/api/projects")
async def list_projects():
    return {"projects": [p.model_dump() for p in projects_db.values()]}


@app.get("/api/projects/{project_id}")
async def get_project(project_id: str):
    if project_id not in projects_db:
        raise HTTPException(status_code=404, detail="项目不存在")
    return projects_db[project_id].model_dump()


@app.post("/api/projects/{project_id}/upload")
async def upload_file(project_id: str, file: UploadFile = File(...)):
    if project_id not in projects_db:
        raise HTTPException(status_code=404, detail="项目不存在")

    os.makedirs(DATA_DIR, exist_ok=True)
    ext = os.path.splitext(file.filename)[1]
    save_path = os.path.join(DATA_DIR, f"{project_id}{ext}")

    content = await file.read()
    with open(save_path, "wb") as f:
        f.write(content)

    projects_db[project_id].file_path = save_path
    projects_db[project_id].file_name = file.filename
    return {"message": "上传成功", "filename": file.filename}


@app.post("/api/projects/{project_id}/analyze")
async def start_analysis(project_id: str):
    if project_id not in projects_db:
        raise HTTPException(status_code=404, detail="项目不存在")

    project = projects_db[project_id]
    if not project.file_path:
        raise HTTPException(status_code=400, detail="请先上传数据文件")

    if project.status == "analyzing":
        raise HTTPException(status_code=400, detail="分析正在进行中")

    project.status = "analyzing"
    pipeline_status[project_id] = {}

    asyncio.create_task(_run_pipeline(project_id))
    return {"message": "分析已启动", "project_id": project_id}


async def _run_pipeline(project_id: str):
    project = projects_db[project_id]
    try:
        raw_data = parse_file(project.file_path)

        orchestrator = PipelineOrchestrator()

        def on_progress(agent_name: str, status: str):
            pipeline_status[project_id][agent_name] = status

        context = {"background": project.background, "project_name": project.name}
        result = await orchestrator.run(raw_data, context, on_progress)

        project.report = result
        project.status = "done"
    except Exception as e:
        project.status = "error"
        pipeline_status[project_id]["error"] = str(e)


@app.get("/api/projects/{project_id}/status")
async def get_analysis_status(project_id: str):
    if project_id not in projects_db:
        raise HTTPException(status_code=404, detail="项目不存在")
    return {
        "project_status": projects_db[project_id].status,
        "pipeline": pipeline_status.get(project_id, {}),
    }


@app.get("/api/projects/{project_id}/report")
async def get_report(project_id: str):
    if project_id not in projects_db:
        raise HTTPException(status_code=404, detail="项目不存在")
    project = projects_db[project_id]
    if project.status != "done":
        raise HTTPException(status_code=400, detail=f"报告未就绪，当前状态：{project.status}")
    return project.report


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5001)
