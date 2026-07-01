from flask import request, jsonify
from apps import DDetBlueprint
from db.services.sys_projects_service import ProjectInfoService


project_info_bp = DDetBlueprint(
    'project_info',
    __name__,
    url_prefix='/ProjectInfo'
)


def _success(msg='成功', data=None, **kwargs):
    payload = {"code": 200, "msg": msg, "data": data}
    payload.update(kwargs)
    return jsonify(payload)


def _error(msg='失败', code=400, data=None, **kwargs):
    payload = {"code": code, "msg": msg, "data": data}
    payload.update(kwargs)
    return jsonify(payload), code


def _get_request_data():
    return request.get_json(silent=True) or {}


@project_info_bp.route('/list', methods=['GET'])
def list_project_info():
    page_num = request.args.get('pageNum', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    filters = {
        "prjName": request.args.get("prjName"),
        "prjCode": request.args.get("prjCode"),
        "prjStatus": request.args.get("prjStatus"),
    }

    total, result = ProjectInfoService.list_project_info(filters, page_num, page_size)
    rows = [item.to_dict() for item in result]

    return _success(
        msg='查询成功',
        data=rows,
        rows=rows,
        total=total,
        pageNum=page_num,
        pageSize=page_size
    )


@project_info_bp.route('/detail', methods=['GET', 'POST'])
def detail_project_info():
    body = _get_request_data()
    project_id = (
        request.args.get('id', type=int)
        or request.args.get('Id', type=int)
        or body.get('id')
        or body.get('Id')
    )

    try:
        project_id = int(project_id)
    except (TypeError, ValueError):
        return _error('缺少参数 id', 400)

    item = ProjectInfoService.get_project_info_by_id(project_id)
    if not item:
        return _error('项目不存在', 404)

    return _success('查询成功', item.to_dict())


@project_info_bp.route('/add', methods=['POST'])
@project_info_bp.route('/create', methods=['POST'])
def add_project_info():
    data = _get_request_data()
    item = ProjectInfoService.add_project_info(data)
    return _success('新增成功', item.to_dict())


@project_info_bp.route('/update', methods=['POST', 'PUT'])
@project_info_bp.route('/edit', methods=['POST', 'PUT'])
def update_project_info():
    data = _get_request_data()
    item = ProjectInfoService.update_project_info(data)
    if not item:
        return _error('项目不存在或参数错误', 404)
    return _success('修改成功', item.to_dict())


@project_info_bp.route('/delete', methods=['POST', 'DELETE'])
@project_info_bp.route('/remove', methods=['POST', 'DELETE'])
def delete_project_info():
    body = _get_request_data()
    ids = []

    if isinstance(body, list):
        ids = body
    elif isinstance(body, dict):
        ids = body.get('ids') or body.get('Ids') or body.get('idList') or []
        if not ids:
            single_id = body.get('id') or body.get('Id')
            if single_id is not None:
                ids = [single_id]

    if not ids and request.args.get('id'):
        ids = [request.args.get('id')]

    parsed_ids = []
    for item in ids:
        try:
            parsed_ids.append(int(item))
        except (TypeError, ValueError):
            continue

    if not parsed_ids:
        return _error('缺少删除 id', 400)

    count = ProjectInfoService.delete_project_info(parsed_ids)
    return _success(f'删除成功，共删除 {count} 条', {"count": count})
