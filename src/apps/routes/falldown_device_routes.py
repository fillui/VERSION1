from logging import getLogger

from flask import request

# 注意这里要导入自定义的 DDetBlueprint，而不是导入 Blueprint
from apps import DDetBlueprint
from apps.schemas.common import CommonResponse, PageResponse
from apps.schemas.falldown_device_vm import FalldownDeviceResp
from db.services.falldown_device_service import FalldownDeviceService
from db.models.falldown_device import FalldownDevice

logger = getLogger(__name__)

falldown_device_bp = DDetBlueprint(
    'falldown_device',
    __name__,
    url_prefix='/device/falldowndevice'
)


@falldown_device_bp.route('/list', methods=['GET'])
def list_falldown_device():
    """查询跌倒设备列表"""

    pageNum = request.args.get('pageNum', default=1, type=int)
    pageSize = request.args.get('pageSize', default=10, type=int)

    DeviceCode = request.args.get('DeviceCode', default=None, type=str)
    Model = request.args.get('Model', default=None, type=str)
    Status = request.args.get('Status', default=None, type=str)

    reqData = {}

    if DeviceCode and DeviceCode.strip():
        reqData['DeviceCode'] = DeviceCode.strip()

    if Model and Model.strip():
        reqData['Model'] = Model.strip()

    if Status and Status.strip():
        reqData['Status'] = Status.strip()

    logger.debug(
        f"查询条件: {reqData}, 分页参数: pageNum={pageNum}, pageSize={pageSize}"
    )

    total, result = FalldownDeviceService.list_falldown_device(
        reqData,
        pageNum,
        pageSize
    )

    model_results = [
        FalldownDeviceResp.model_validate(item)
        for item in result
    ]

    logger.debug(f'Fetched FalldownDevice: {model_results}')

    return PageResponse.success(
        total=total,
        page_num=pageNum,
        page_size=pageSize,
        data_list=model_results
    )


@falldown_device_bp.route('/add', methods=['POST'])
def add_falldown_device():
    """新增跌倒设备"""

    try:
        data = request.get_json(silent=True)

        if not data:
            return CommonResponse.fail(message="请求体不能为空")

        logger.debug(f"新增 FalldownDevice 原始数据: {data}")

        req = FalldownDeviceResp.model_validate(data)

        falldown_device_db = FalldownDevice(
            **req.model_dump(exclude_unset=True)
        )

        # 兼容前端字段 ContactPhones，避免家属电话丢失
        if 'ContactPhones' in data and hasattr(falldown_device_db, 'ContactPhones'):
            falldown_device_db.ContactPhones = data.get('ContactPhones')

        added_model = FalldownDeviceService.add(falldown_device_db)

        resp = FalldownDeviceResp.model_validate(added_model)

        return CommonResponse.success(resp)

    except Exception as e:
        logger.exception("Error adding falldown_device")
        return CommonResponse.fail(message=str(e))


# 兼容两种前端写法：
# POST /device/falldowndevice/update
# PUT  /device/falldowndevice/edit
@falldown_device_bp.route('/update', methods=['POST', 'PUT'])
@falldown_device_bp.route('/edit', methods=['POST', 'PUT'])
def update_falldown_device():
    """修改跌倒设备"""

    try:
        data = request.get_json(silent=True)

        if not data:
            return CommonResponse.fail(message="请求体不能为空")

        if 'Id' not in data or data.get('Id') in (None, '', 0):
            return CommonResponse.fail(message="请求体必须包含 Id 字段")

        logger.debug(f"修改 FalldownDevice 原始数据: {data}")

        model_data = FalldownDeviceResp.model_validate(data)

        model = FalldownDevice(
            **model_data.model_dump(exclude_unset=True)
        )

        # 兼容前端字段 ContactPhones，确保家属电话可以被更新
        if 'ContactPhones' in data and hasattr(model, 'ContactPhones'):
            model.ContactPhones = data.get('ContactPhones')

        result = FalldownDeviceService.update(model)

        if not result:
            return CommonResponse.fail(
                message=f"FalldownDevice(id={data.get('Id')}) 不存在"
            )

        logger.info(f"Updated FalldownDevice: {result.Id}")

        return CommonResponse.success(
            FalldownDeviceResp.model_validate(result)
        )

    except Exception as e:
        logger.exception("Error updating falldown_device")
        return CommonResponse.fail(message=str(e))


def parse_delete_ids(ids=None):
    """
    兼容多种删除参数格式：
    1. DELETE /device/falldowndevice/delete/1
    2. DELETE /device/falldowndevice/delete/1,2,3
    3. POST   /device/falldowndevice/delete，请求体为 1
    4. POST   /device/falldowndevice/delete，请求体为 [1,2,3]
    5. POST   /device/falldowndevice/delete，请求体为 {"ids":[1,2,3]}
    6. POST   /device/falldowndevice/delete，请求体为 {"Ids":"1,2,3"}
    """

    raw_ids = None

    if ids:
        raw_ids = ids
    else:
        data = request.get_json(silent=True)

        if data is None:
            return []

        if isinstance(data, dict):
            raw_ids = (
                data.get('ids')
                or data.get('Ids')
                or data.get('id')
                or data.get('Id')
            )
        else:
            raw_ids = data

    if raw_ids is None:
        return []

    if isinstance(raw_ids, int):
        return [raw_ids]

    if isinstance(raw_ids, str):
        return [
            int(item)
            for item in raw_ids.split(',')
            if item.strip()
        ]

    if isinstance(raw_ids, list):
        return [
            int(item)
            for item in raw_ids
            if str(item).strip()
        ]

    return []


# 兼容两种前端写法：
# POST   /device/falldowndevice/delete
# DELETE /device/falldowndevice/delete/1,2,3
@falldown_device_bp.route('/delete', methods=['POST', 'DELETE'])
@falldown_device_bp.route('/delete/<ids>', methods=['POST', 'DELETE'])
def delete_falldown_device(ids=None):
    """删除跌倒设备"""

    try:
        id_list = parse_delete_ids(ids)

        if not id_list:
            return CommonResponse.fail(message="没有有效的ID可删除")

        deleted_count = 0
        failed_ids = []

        for mid in id_list:
            if FalldownDeviceService.delete(mid):
                deleted_count += 1
            else:
                failed_ids.append(mid)

        logger.info(
            f"Deleted {deleted_count}/{len(id_list)} FalldownDevice records"
        )

        if failed_ids:
            logger.warning(f"Failed to delete IDs: {failed_ids}")

        return CommonResponse.success(
            data={
                "deletedCount": deleted_count,
                "failedIds": failed_ids,
                "totalIds": len(id_list)
            },
            message=f"成功删除 {deleted_count} 条记录"
        )

    except Exception as e:
        logger.exception("Error deleting falldown_device")
        return CommonResponse.fail(message=str(e))