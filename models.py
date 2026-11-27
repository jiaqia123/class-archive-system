from pydantic import BaseModel,Field
from datetime import datetime

# 登录模型
class Login(BaseModel):
    account: str
    password: str

# 更新密码
class UpdatePwd(BaseModel):
    old_password: str
    new_password: str

# 学生 修改档案
class Archivechange(BaseModel):
    new_phone : str = None          # 手机号
    new_dorm : str = None       # 宿舍号
    new_hometown : str = None       # 籍贯
    new_remark : str = None     # 备注

# 管理员 添加档案信息
class AddArchive(BaseModel):
    archive_account    :    str         # 学号
    archive_real_name  :    str            # 姓名
    archive_gender     :    str  = "男"            # 性别
    archive_birthday   :    datetime             # 出生日期
    archive_major      :    str           # 专业
    archive_class_name :    str           # 班级
    # archive_hometown   :    str            # 籍贯
    # archive_dorm       :    str         # 宿舍号
    # archive_remark     :    str           # 备注
    # archive_phone      :    str=Field(...,min_length=11,max_length=11)             # 手机号

# 管理员 修改档案
class UpdateArchive(BaseModel):
    # archive_account    :    str=None         # 学号（不可改）
    archive_real_name  :    str=None            # 姓名
    archive_gender     :    str="男"              # 性别
    archive_birthday   :    datetime=None             # 出生日期
    archive_hometown   :    str=None            # 籍贯
    archive_major      :    str=None           # 专业
    archive_class_name :    str=None           # 班级
    archive_dorm       :    str=None         # 宿舍号
    archive_remark     :    str=None           # 备注
    archive_phone      :    str=None,Field(None,min_length=11,max_length=11)        # 手机号

class Notice_add(BaseModel):
    notice_title : str
    notice_content : str

class Notice_update(BaseModel):
    notice_title : str = None
    notice_content : str = None