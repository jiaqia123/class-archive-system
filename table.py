from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from database import Base

# 信息表（t_user）——存放所有登录账号，学生与管理员共用，role 区分
class User(Base):
    __tablename__ = "t_user"

    user_id      = Column(Integer, primary_key=True, autoincrement=True)
    user_account = Column(String(20), unique=True)   # 学号/工号（登录凭证）
    user_pwd     = Column(String(64))                # 密码（初始 123456，建议 MD5）
    user_avatar  = Column(String(255))              # 头像路径
    user_role    = Column(Integer, default=0)        # 0-学生 1-管理员


# 通知表（t_notice）
class Notice(Base):
    __tablename__ = "t_notice"

    notice_id           = Column(Integer, primary_key=True, autoincrement=True)
    notice_title        = Column(String(100))               # 标题
    notice_content      = Column(String(255))               # 内容
    notice_time         = Column(DateTime)                  # 发布时间
    notice_update_time  = Column(DateTime)                  # 最后修改时间


# 档案表（t_archive）——与用户表通过学号一一对应
class Archive(Base):
    __tablename__ = "t_archive"

    archive_id         = Column(Integer, primary_key=True, autoincrement=True)
    archive_account    = Column(String(20), unique=True)   # 学号
    archive_real_name  = Column(String(20))                # 姓名
    archive_gender     = Column(String(2))                 # 性别
    archive_birthday   = Column(DateTime)                  # 出生日期
    archive_hometown   = Column(String(50))                # 籍贯
    archive_major      = Column(String(50))                # 专业
    archive_class_name = Column(String(50))                # 班级
    archive_dorm       = Column(String(30))                # 宿舍号
    archive_remark     = Column(String(255))               # 备注
    archive_phone      = Column(String(11))                # 手机号
