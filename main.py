import shutil

import pandas as pd
from fastapi import FastAPI, Depends, HTTPException, File, UploadFile
from sqlalchemy import func
from sqlalchemy.orm import Session
from models import *
from table import *
from database import *
import os
from starlette.responses import FileResponse
from fastapi.staticfiles import StaticFiles

# 创建所有的表
Base.metadata.create_all(bind=engine)

app = FastAPI()

# 静态资源与上传头像：/static/...（CSS/JS/图片）——前缀不与 /api 冲突
app.mount("/static", StaticFiles(directory="static"), name="static")


# 刘佳强
# 用户 登录表
@app.post("/api/auth/login")
def login(user: Login , db: Session = Depends(get_db)):
    res = db.query(User).filter((User.user_account == user.account) & (User.user_pwd == user.password)).first()
    if not res:
        raise HTTPException(status_code=401, detail="账号或密码错误")

    return {
        "code": 200,
        "msg": "登录成功",
        "data":
        {
            "user_id": res.user_id,
            "account": res.user_account,
            "role": res.user_role,
            "avatar": res.user_avatar,
        }
    }
# 已测试


# 刘佳强
# 用户 修改密码，根据学号
@app.put("/api/auth/password")
def update_pwd(user_account: str , pwd: UpdatePwd , db: Session = Depends(get_db)):
    res = db.query(User).filter(User.user_account == user_account).first()
    if not res:
        raise HTTPException(status_code=404, detail="该用户不存在")

    if pwd.old_password != res.user_pwd:
        raise HTTPException(status_code=404, detail="原密码错误")

    res.user_pwd = pwd.new_password
    db.commit()

    return {
        "code": 200,
        "msg": "密码修改成功",
    }
# 已测试


# 刘佳强
# 管理员/用户 查看通知
@app.get("/api/notices")
def get_notices(db: Session = Depends(get_db)):
    notices = db.query(Notice).all()
    if not notices:
        raise HTTPException(status_code=404, detail="目前没有通知")

    return {
        "code": 200,
        "msg": "查询成功",
        "data": notices
    }
# 已测试

# 刘佳强
# 管理员/用户 根据ID查看通知
@app.get("/api/notices/{notice_id}")
def get_notice(notice_id: int, db: Session = Depends(get_db)):
    notice = db.query(Notice).filter(Notice.notice_id == notice_id).first()
    if not notice:
        raise HTTPException(status_code=404, detail="未找到该通知")

    return {
        "code": 200,
        "msg": "查询成功",
        "data": notice
    }
# 已测试


# 刘佳强
# 管理员 导出所有学生档案
@app.get("/api/admin/archives/export")
def export_archives(db:Session = Depends(get_db)):
    # 1. 查出全部档案
    res = db.query(Archive).order_by(Archive.archive_id).all()
    # 2. 把每条档案转成字典，放进列表（字段顺序与导入模板第2行一致）
    rows = []
    for a in res:
        rows.append({
            "archive_account":    a.archive_account,
            "archive_real_name":  a.archive_real_name,
            "archive_gender":     a.archive_gender,
            "archive_birthday":   a.archive_birthday,
            "archive_hometown":   a.archive_hometown,
            "archive_major":      a.archive_major,
            "archive_class_name": a.archive_class_name,
            "archive_dorm":       a.archive_dorm,
            "archive_remark":     a.archive_remark,
            "archive_phone":      a.archive_phone
        })
    # 3. 生成 Excel
    df = pd.DataFrame(rows)
    path = "static/download/学生信息统计表_导出.xlsx"
    df.to_excel(path, index=False, startrow=1)
    # 4. 下载文件
    return FileResponse(path, filename="学生信息统计表_导出.xlsx")


# 史开超
# 管理员 学生 查看用户个人信息
@app.get("/api/profile")
async def get_profile(user_id : int , db : Session = Depends(get_db)):
    res = db.query(User).filter(User.user_id == user_id).first()
    if not res:
        raise HTTPException(status_code=404 , detail="用户不存在")

    return { "code": 200,
             "msg": "成功",
             "data":
            {
                "account": res.user_account,
                "role": res.user_role,
                "avatar": res.user_avatar
            }
    }
# 已测试


# 史开超
# 管理员 学生 修改用户头像
@app.post("/api/profile")
def update_avatar(user_id : int , file : UploadFile =File(...) , db : Session = Depends(get_db)):
    '''
        判断用户是否存在，上传的文件是否为图片及上传文件大小
    '''

    res = db.query(User).filter(User.user_id == user_id).first()
    if not res:
        raise HTTPException(status_code=404 , detail="用户不存在")

    if not file.content_type.startswith("image"):
        raise HTTPException(status_code=400 , detail="仅支持 JPG、PNG、GIF 格式")

    if file.size > 100*1024**2:
        raise HTTPException(status_code=413 , detail="上传文件过大")

    ext = file.filename.split('.')[-1]
    ts = datetime.now().timestamp()
    new_file_name = f"static/uploads/avatar_{user_id}_{int(ts)}.{ext}"
    '''
    创建目录文件，如果存在不报错，不存在则创建
    '''
    upload_dir = "static/uploads"
    os.makedirs(upload_dir, exist_ok=True)

    with open(f"{new_file_name}", "wb") as f:
        shutil.copyfileobj(file.file, f)

    res.user_avatar = new_file_name
    db.commit()
    db.refresh(res)
    return {
        "code": 200,
        "msg": "成功",
        "data": {"avatar": new_file_name }
    }
# 已测试

# 史开超
# 学生 获取学生档案
@app.get("/api/student/archive")
def get_archive(archive_id : int , db : Session = Depends(get_db)):
    res = db.query(Archive).filter(Archive.archive_id == archive_id).first()
    if not res:
        raise HTTPException(status_code=404, detail="学生不存在")

    return {
        "code": 200,
        "msg": "成功",
        "data": res
    }
# 已测试


# 史开超
# 根据学生学号获取学生档案
@app.get("/api/student/archive-by-account")
def get_archive_by_account(user_account: str = None, db: Session = Depends(get_db)):
    if not user_account:
        raise HTTPException(status_code=400, detail="缺少账号参数")
    res = db.query(Archive).filter(Archive.archive_account == user_account).first()
    if not res:
        raise HTTPException(status_code=404, detail="尚未建立个人档案，请联系管理员录入")
    return {"code": 200, "msg": "成功", "data": res}


# 史开超
# 学生  修改学生档案
@app.put("/api/student/archive")
def update_archive(archive_id : int , upa : Archivechange, db : Session = Depends(get_db)):
    res = db.query(Archive).filter(Archive.archive_id == archive_id).first()
    if not res:
        raise HTTPException(status_code=404, detail="学生不存在")

    if upa.new_phone:
        res.archive_phone=upa.new_phone

    if upa.new_dorm:
        res.archive_dorm=upa.new_dorm

    if upa.new_hometown:
        res.archive_hometown=upa.new_hometown

    if upa.new_remark:
        res.archive_remark=upa.new_remark

    db.commit()
    db.refresh(res)
    return {
        "code": 200,
        "msg": "成功",
        "data": "修改成功"
    }
# 已测试


# 史开超
# 查看全部通知
@app.get("/api/notices_by_page")
def get_notices_as_page(page : int = 1 , size : int = 5 , db : Session = Depends(get_db)):
    '''
    分页查看通知，可自定义页数及每页几条
    '''
    res = db.query(Notice).offset(page * size - size).limit(size).all()
    list1 = []
    for notice in res:
        a = {
            "notice_id" : notice.notice_id,
            "title" : notice.notice_title,
            "create_time" : notice.notice_time
        }

        list1.append(a)

    return {
        "code": 200,
        "msg": "成功",
        "data": list1
    }
# 已测试

# 武文峰
#获取档案列表
@app.get("/api/admin/archives")
def get_archives(page:int=1,step:int=10,db:Session = Depends(get_db)):
    res=db.query(Archive).offset(page*step-step).limit(step).all()#.offset().limit()的分页查询
    return { "code": 200, "msg": "成功", "data":res}
# 已测试

# 武文峰
#获取单个档案详细内容
@app.get("/api/admin/archives/{id}")
def get_archive(id:int,db:Session = Depends(get_db)):
    res=(db.query(Archive).filter(Archive.archive_id==id).first())#id过滤获取档案并做空值判断
    if res is None:
        raise HTTPException (status_code=404,detail='档案不存在')
    return { "code": 200, "msg": "成功", "data":res}
# 已测试

# 武文峰
# 管理员 新增档案
@app.post("/api/admin/archives")
def add_archive(Archives:AddArchive,db:Session = Depends(get_db)):
    '''
        管理员输入学号首先根据user表进行一次学号判断学生里是否已存在，不存在则返回404
        存在则根据Archive表判断档案是否存在，存在则返回409不允许添加，不存在则允许新增档案
    '''
    res=db.query(User).filter(User.user_account == Archives.archive_account).first()
    if res is None:
        raise HTTPException(status_code=404,detail="学号不存在")
    res=db.query(Archive).filter(Archive.archive_account == Archives.archive_account).first()
    if res:
        raise HTTPException(status_code=409,detail="学生档案已存在")
    res=Archive(
                        archive_account=Archives.archive_account,
                        archive_real_name=Archives.archive_real_name,
                        archive_gender=Archives.archive_gender,
                        archive_birthday=Archives.archive_birthday,
                        archive_major=Archives.archive_major,
                        archive_class_name=Archives.archive_class_name,
                        # archive_hometown=Archives.archive_hometown,
                        # archive_dorm=Archives.archive_dorm,
                        # archive_remark=Archives.archive_remark,
                        # archive_phone=Archives.archive_phone
                    )
    db.add(res)
    db.commit()
    return { "code": 200, "msg": "档案添加成功"}
# 已测试

# 武文峰
#修改档案
@app.put("/api/admin/archives/{account}")
def updatearchive(archives:UpdateArchive,account:str,db:Session = Depends(get_db)):
    '''
    首先对管理员想要修改的学生学号判断是否存在档案
    然后遍历数据库获得指定学号对应的数据并进行更新
    模型体使用None实现档案内容部分修改
    :param archives:
    :param id:
    :param db:
    :return:
    '''
    res=db.query(Archive).filter(Archive.archive_account==account).first()
    if res is None:
        raise HTTPException(status_code=404,detail='档案不存在')
    for a in db.query(Archive).all():
        if a.archive_account == account:
            if archives.archive_real_name:
                a.archive_real_name = archives.archive_real_name
            if archives.archive_gender:
                a.archive_gender = archives.archive_gender
            if archives.archive_birthday:
                a.archive_birthday = archives.archive_birthday
            if archives.archive_hometown:
                a.archive_hometown = archives.archive_hometown
            if archives.archive_major:
                a.archive_major = archives.archive_major
            if archives.archive_class_name:
                a.archive_class_name = archives.archive_class_name
            if archives.archive_dorm:
                a.archive_dorm = archives.archive_dorm
            if archives.archive_remark:
                a.archive_remark = archives.archive_remark
            if archives.archive_phone:
                a.archive_phone = archives.archive_phone
    db.commit()
    return { "code": 200, "msg": "档案修改成功"}
# 已测试

# 武文峰
# 删除档案
@app.delete("/api/admin/archives/{id}")
def delete_archive(id:int,db:Session = Depends(get_db)):
    res=db.query(Archive).filter(Archive.archive_id==id).first()
    if res is None:
        raise HTTPException(status_code=404,detail='档案不存在')
    db.delete(res)
    db.commit()
    return { "code": 200, "msg": "删除成功"}
# 已测试


# 牛志喜
#6.4管理员端，学生账号
#添加学生账号
@app.post("/api/admin/students")
def add_student(account:str,db: Session = Depends(get_db)):
    #先判断学生账号是否存在
    res = db.query(User).filter(User.user_account == account).first()
    if res:
        raise HTTPException(status_code=400,detail="账号已存在！")
    #账号不存在则可以添加新账号
    ls_user = User(
        user_account = account,user_pwd="123456",user_role= 0 )
    #档案表也需要同步添加账号
    # ls_archive = Archive(archive_account= account)
    # db.add(ls_archive)
    db.add(ls_user)
    db.commit()
    db.refresh(ls_user)
    return { "code": 200, "msg": "成功", "data": ls_user }
# 已测试


# 牛志喜
# 管理员 学生账号列表
@app.get("/api/admin/students")
    #获取分页第几页，默认五条一页
def get_students(page:int = 1,student_account:str = None,db: Session = Depends(get_db)):
    #判断参数是否存在
    if student_account:
    #存在则说明查询单个学生档案，默认不分页
        res_account = db.query(User).filter(User.user_account == student_account).first()
        # 若没查到学生账号则说明学生不存在，则报错
        if not res_account:
            raise HTTPException(status_code=400, detail="参数错误，未查询到该账号")
        #存在返回该学生信息
        ls = []
        ls.append({
            "用户id":res_account.user_id,
            "用户账号":res_account.user_account,
            "用户头像":res_account.user_avatar,
            "用户权限":res_account.user_role
        })
        return {"code": 200, "msg": "成功", "data": ls }
    #参数不存在则分页查询全部学生信息
    else:
        # 什么都不传，默认查询全部
        res_all = db.query(User).filter(User.user_role == 0).offset(page * 5 - 5).limit(5).all()
        ls = []
        ls = ({
            "用户id": res_all.user_id,
            "用户账号": res_all.user_account,
            "用户头像": res_all.user_avatar,
            "用户权限": res_all.user_role
        } for res_all in res_all)
        return {"code": 200, "msg": "成功", "data": ls }
#     已测试


# 牛志喜
#6.7 管理员统计
#统计班级人数
@app.get("/api/admin/stats/class-count")
def get_count(class_name:str = None,db: Session = Depends(get_db)):
    # 传了班级
    if class_name:
        #查询单个班级的人数
        res_class = db.query(Archive).filter(Archive.archive_class_name == class_name).count()
        #若没有数据则报错
        if not res_class:
            raise HTTPException(status_code=400, detail=f"{class_name}班没有学生")
        count = [{"class_name": class_name, "count": res_class}]
        return { "code": 200, "msg": "成功", "班级人数": count }

    #没传班级，按班级分组 ****
    #小a一下
    #分组聚合查询每个班级人数，返回元组，默认人数列设为count_num
    res_all = db.query(Archive.archive_class_name,
                       func.count(Archive.archive_id).label("count_num")
                       ).group_by(Archive.archive_class_name).all()
    #所有班级都没人
    if not res_all:
        raise HTTPException(status_code=400, detail="没有学生")
    #定义一个列表解包存储班级和对应人数
    count = []
    for res in res_all:
        count.append(
            {"class_name": res.archive_class_name, "班级人数": res.count_num}
        )
    #返回每个班级和对应人数
    return { "code": 200, "msg": "成功", "分班": count }
# 已测试


# 牛志喜
#6.8扩展接口
# 管理员 重置密码
@app.put("/api/admin/students/{user_id}/reset-password")
def reset_password(user_account:str,db: Session = Depends(get_db)):
    res = db.query(User).filter(User.user_account == user_account).first()
    if not res:
        raise HTTPException(status_code=400, detail="参数错误，未查询到该学生")
    #查找到对应学生账号，直接重置
    res.user_pwd = "123456"
    db.commit()
    return { "code": 200, "msg": "重置密码成功"}
# 已测试


# 牛志喜
##管理员删除学生账号
@app.delete("/api/admin/students")
def delete_student(user_account:str, db: Session = Depends(get_db)):
    #根据学生学号查询对应信息
    res = db.query(User).filter(User.user_account == user_account).first()
    if not res:
        raise HTTPException(status_code=400, detail="参数错误，未查询到该学生")
    #查询到该学生则直接删除学生表对应数据
    db.delete(res)
    #再判断档案表中是否有学生信息
    res_archive = db.query(Archive).filter(Archive.archive_account == res.user_account).first()
    # if not res_archive:
    #     raise HTTPException(status_code=400, detail="参数错误，未查询到该学生档案")
    if res_archive:
        # 查询到也需要同步进行删除
        db.delete(res_archive)
    #提交
    db.commit()
    return { "code": 200, "msg": "删除账号成功"}
# 已测试


# 共同完成
# 接收学生信息统计表，将数据导入Archive表里
@app.post("/api/admin/archives/import")
def receive_files(file : UploadFile = File(...),db:Session = Depends(get_db)):
    df = pd.read_excel(file.file,header=1)
    records = df.to_dict('records')
    # 新增这一行：把 NaN 统一转成 None
    records = [{k: (None if pd.isna(v) else v) for k, v in row.items()} for row in records]

    count_change = 0
    count_add = 0
    count_del = 0
    for dict in records:
        res_a = db.query(Archive).filter(Archive.archive_account == dict['archive_account']).first()
        res_u = db.query(User).filter(User.user_account == dict['archive_account']).first()

        # 学生不存在添加学生并添加档案
        if not res_u and dict['archive_account']:
            u = User(user_account=dict['archive_account'], user_pwd="123456")
            db.add(u)
            res = Archive(
                archive_account=dict['archive_account'],
                archive_real_name=dict['archive_real_name'],
                archive_gender=dict['archive_gender'],
                archive_birthday=dict['archive_birthday'],
                archive_hometown=dict['archive_hometown'],
                archive_major=dict['archive_major'],
                archive_class_name=dict['archive_class_name'],
                archive_dorm=dict['archive_dorm'],
                archive_remark=dict['archive_remark'],
                archive_phone=dict['archive_phone']
            )
            db.add(res)
            count_add += 1
        #     学生存在，档案不存在增加
        elif not res_a and res_u:
            res = Archive(
                archive_account=dict['archive_account'],
                archive_real_name=dict['archive_real_name'],
                archive_gender=dict['archive_gender'],
                archive_birthday=dict['archive_birthday'],
                archive_hometown=dict['archive_hometown'],
                archive_major=dict['archive_major'],
                archive_class_name=dict['archive_class_name'],
                archive_dorm=dict['archive_dorm'],
                archive_remark=dict['archive_remark'],
                archive_phone=dict['archive_phone']
            )
            db.add(res)
            count_add += 1
        #     档案存在修改
        elif res_a:
            res_a.archive_account = dict['archive_account']
            res_a.archive_real_name = dict['archive_real_name']
            res_a.archive_gender = dict['archive_gender']
            res_a.archive_birthday = dict['archive_birthday']
            res_a.archive_hometown = dict['archive_hometown']
            res_a.archive_major = dict['archive_major']
            res_a.archive_class_name = dict['archive_class_name']
            res_a.archive_dorm = dict['archive_dorm']
            res_a.archive_remark = dict['archive_remark']
            res_a.archive_phone = dict['archive_phone']
            count_change += 1
        #     失败则是学号都没有则失败
        else:
            count_del += 1
    db.commit()

    if count_add == 0 and count_change == 0:
        raise HTTPException(status_code=404, detail="批量上传失败")
    return  { "code": 200, "msg": "批量上传成功", "data": {
            "已添加数量": count_add,
            "已修改数量": count_change,
            "上传失败数量": count_del
        }
    }
# 已测试


# 张颖杰
# 用户下载文件（学生信息统计表.xlsx）模板，方便后续导入数据
@app.get("/api/admin/archives/import-template")
def import_template():
    # 在项目根目录下创建download目录，将设定好的学生信息统计表.xlsx放入其中
    return FileResponse("download/学生信息统计表.xlsx", filename="学生信息统计表.xlsx")


# 张颖杰
# 管理员增删改通知管理
# 管理员 增加通知
@app.post("/api/admin/notices")
def notices_add(na : Notice_add , db: Session = Depends(get_db)):
    res = Notice(
        notice_title = na.notice_title,
        notice_content = na.notice_content,
        notice_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        notice_update_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
)
    db.add(res)
    db.commit()
    db.refresh(res)
    return { "code": 200,
             "msg": "增加成功",
             "data":{
                 "notice_id": res.notice_id,"notice_title":res.notice_title,"notice_content":res.notice_content,"notice_time":res.notice_time
             }
        }
# 已测试


# 张颖杰
# 管理员修改通知
@app.put("/api/admin/notices/{id}")
def notices_update(id : int ,nu:Notice_update, db: Session = Depends(get_db)):
    res = db.query(Notice).filter(Notice.notice_id == id).first()
    if not res:
        raise HTTPException(status_code=404, detail="公告未找到！")

    if nu.notice_title:
        res.notice_title = nu.notice_title
    if nu.notice_content:
        res.notice_content = nu.notice_content

    res.notice_update_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    db.commit()
    db.refresh(res)
    return { "code": 200,
             "msg": "修改成功",
             "data":{
                 "notice_id": res.notice_id,"notice_title":res.notice_title,"notice_content":res.notice_content,"notice_time":res.notice_time,"notice_update_time":res.notice_update_time
             }
        }

# 已测试


# 张颖杰
# 管理员删除通知
@app.delete("/api/admin/notices/{id}")
def notices_delete(id : int , db: Session = Depends(get_db)):
    res = db.query(Notice).filter(Notice.notice_id == id).first()
    if not res:
        raise HTTPException(status_code=404, detail="公告未找到！")

    db.delete(res)
    db.commit()
    return { "code": 200,
             "msg": "删除成功",
        }



from starlette.exceptions import HTTPException as StarletteHTTPException

_PAGES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pages")

# 共同开发
# 前端映射
@app.get("/", include_in_schema=False)
async def index_page():
    page = os.path.join(_PAGES_DIR, "index.html")
    if os.path.exists(page):
        return FileResponse(page)
    raise StarletteHTTPException(status_code=404, detail="页面不存在")

# 共同开发
@app.get("/{page_name}", include_in_schema=False)
async def serve_page(page_name: str):
    # 阻止把 . 以外的异常当作文件路径，避免目录穿越
    safe = os.path.basename(page_name)
    if not safe.endswith(".html"):
        safe += ".html"
    page = os.path.join(_PAGES_DIR, safe)
    if os.path.isfile(page):
        return FileResponse(page)
    raise StarletteHTTPException(status_code=404, detail="页面不存在")