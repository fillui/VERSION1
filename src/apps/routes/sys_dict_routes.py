from logging import getLogger

from flask import request

from apps import DDetBlueprint
from apps.schemas.common import CommonResponse

logger = getLogger(__name__)

sys_dict_bp = DDetBlueprint(
    'sys_dict',
    __name__,
    url_prefix='/system/dict/data'
)


@sys_dict_bp.route('/type', methods=['GET'])
def get_dict_data_by_type():
    """
    获取字典数据
    前端调用：
    GET /system/dict/data/type?dictType=sys_normal_disable
    """

    dict_type = request.args.get('dictType', default='', type=str)

    logger.info(f"获取字典数据: dictType={dict_type}")

    if dict_type == 'sys_normal_disable':
        return CommonResponse.success(data=[
            {
                "dictLabel": "正常",
                "dictValue": "0"
            },
            {
                "dictLabel": "停用",
                "dictValue": "1"
            }
        ])

    return CommonResponse.success(data=[])