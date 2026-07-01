from typing import Optional, Tuple
from datetime import datetime

from sqlalchemy import and_

from db.models.falldown_device import FalldownDevice
from db import *


class FalldownDeviceService:

    @staticmethod
    def list_falldown_device(
        filters: Optional[dict] = None,
        page_num: int = 1,
        page_size: int = 10
    ) -> Tuple[int, list[FalldownDevice]]:
        """分页查询跌倒设备"""

        with Session(engine) as session:
            base_query = session.query(FalldownDevice)
            sql_filters = []

            if filters:
                for key, value in filters.items():
                    if value is None or value == "":
                        continue

                    if not hasattr(FalldownDevice, key):
                        continue

                    column = getattr(FalldownDevice, key)

                    # 设备编码、型号做模糊查询
                    if key in ["DeviceCode", "Model"]:
                        sql_filters.append(column.like(f"%{value}%"))
                    else:
                        sql_filters.append(column == value)

            if sql_filters:
                base_query = base_query.filter(and_(*sql_filters))

            total = base_query.count()

            result = (
                base_query
                .order_by(FalldownDevice.Id.desc())
                .offset((page_num - 1) * page_size)
                .limit(page_size)
                .all()
            )

            return total, result

    @staticmethod
    def add(falldown_device: FalldownDevice) -> Optional[FalldownDevice]:
        """新增跌倒设备"""

        with Session(engine) as session:
            try:
                falldown_device.Id = None

                if not falldown_device.CreateTime:
                    falldown_device.CreateTime = datetime.now()

                if not falldown_device.UpdateTime:
                    falldown_device.UpdateTime = datetime.now()

                session.add(falldown_device)
                session.flush()

                new_id = falldown_device.Id

                session.commit()

                return (
                    session.query(FalldownDevice)
                    .filter(FalldownDevice.Id == new_id)
                    .first()
                )

            except Exception as e:
                session.rollback()
                print(f"添加失败: {str(e)}")
                import traceback
                traceback.print_exc()
                return None

    @staticmethod
    def get_by_id(Id: int) -> Optional[FalldownDevice]:
        """根据 ID 查询跌倒设备"""

        with Session(engine) as session:
            return (
                session.query(FalldownDevice)
                .filter(FalldownDevice.Id == Id)
                .first()
            )

    @staticmethod
    def get_all_falldown_device() -> list[FalldownDevice]:
        """查询所有跌倒设备"""

        with Session(engine) as session:
            return session.query(FalldownDevice).all()

    @staticmethod
    def update(falldown_device: FalldownDevice) -> Optional[FalldownDevice]:
        """修改跌倒设备"""

        with Session(engine) as session:
            try:
                if not falldown_device.Id:
                    return None

                existing = (
                    session.query(FalldownDevice)
                    .filter(FalldownDevice.Id == falldown_device.Id)
                    .first()
                )

                if not existing:
                    return None

                # 只更新业务字段，避免乱改 SQLAlchemy 内部字段
                update_fields = [
                    "DeviceCode",
                    "Status",
                    "Model",
                    "ContactPhones",
                    "Phone",
                    "Flag",
                    "CreateBy",
                    "UpdateBy",
                    "Remark",
                    "DeleteTime",
                ]

                for field in update_fields:
                    if hasattr(falldown_device, field):
                        value = getattr(falldown_device, field)
                        if value is not None:
                            setattr(existing, field, value)

                existing.UpdateTime = datetime.now()

                session.commit()
                session.refresh(existing)

                return existing

            except Exception as e:
                session.rollback()
                print(f"修改失败: {str(e)}")
                import traceback
                traceback.print_exc()
                return None

    @staticmethod
    def delete(Id: int) -> bool:
        """删除跌倒设备"""

        with Session(engine) as session:
            try:
                model = (
                    session.query(FalldownDevice)
                    .filter(FalldownDevice.Id == Id)
                    .first()
                )

                if not model:
                    return False

                session.delete(model)
                session.commit()

                return True

            except Exception as e:
                session.rollback()
                print(f"删除失败: {str(e)}")
                import traceback
                traceback.print_exc()
                return False