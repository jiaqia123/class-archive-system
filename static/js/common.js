/* =========================================================
   学生档案管理系统 - 公共脚本
   依赖：无。请在 <body> 内先引入本文件。
   ========================================================= */
(function (w) {
  "use strict";

  /* ---------- 常量 ---------- */
  var API = "";                 // 同源部署，空串即可
  var ROLE = { STUDENT: 0, ADMIN: 1 };
  var ROLE_TEXT = { 0: "学生", 1: "管理员" };

  /* ---------- 登录态 ---------- */
  var USER_KEY = "cas_user";
  function getUser() {
    try { return JSON.parse(localStorage.getItem(USER_KEY)) || null; }
    catch (e) { return null; }
  }
  function setUser(u) { localStorage.setItem(USER_KEY, JSON.stringify(u)); }
  function clearUser() { localStorage.removeItem(USER_KEY); }
  function currentUser() { return getUser(); }

  /* 登录守卫：无登录信息跳登录页 */
  function requireLogin() {
    var u = getUser();
    if (!u || !u.user_id) { location.href = "login.html"; return null; }
    return u;
  }

  /* 角色守卫 */
  function requireRole(role) {
    var u = requireLogin();
    if (u && Number(u.role) !== role) {
      location.href = (Number(u.role) === ROLE.ADMIN) ? "admin_home.html" : "student_notices.html";
      return null;
    }
    return u;
  }

  /* ---------- 头像 URL 转换 ----------
     后端存储值为 "static/uploads/xxx.jpg"，前端访问地址为 "/static/uploads/xxx.jpg" */
  function avatarUrl(path) {
    if (!path) return "/static/img/default_avatar.svg";
    if (/^https?:\/\//.test(path)) return path;
    if (path.indexOf("/static/") === 0) return path;
    if (path.indexOf("static/") === 0) return "/" + path;
    return "/" + path;
  }

  /* ---------- 请求封装 ---------- */
  function request(method, url, opts) {
    opts = opts || {};
    var init = { method: method, headers: {} };
    var full = API + url;
    if (method !== "GET") {
      init.headers["Content-Type"] = "application/json";
    }
    if (opts.body !== undefined) {
      init.body = (typeof opts.body === "string") ? opts.body : JSON.stringify(opts.body);
    }
    if (opts.headers) { Object.assign(init.headers, opts.headers); }

    return fetch(full, init).then(function (resp) {
      // 处理 204 等
      if (resp.status === 204) return { code: 200, msg: "成功" };
      return resp.json().catch(function () { return { code: resp.status, msg: "请求失败" }; })
        .then(function (data) {
          if (!resp.ok) {
            // FastAPI HTTPException 返回 {detail: "..."}
            var msg = data && data.detail ? data.detail : (data && data.msg ? data.msg : ("请求失败(" + resp.status + ")"));
            var err = new Error(msg);
            err.status = resp.status;
            err.data = data;
            throw err;
          }
          if (data && data.code !== undefined && data.code !== 200) {
            var e2 = new Error(data.msg || "操作失败");
            e2.status = data.code;
            e2.data = data;
            throw e2;
          }
          return data;
        });
    });
  }
  var api = {
    get: function (url, params) {
      if (params) {
        var q = Object.keys(params).filter(function (k) { return params[k] !== undefined && params[k] !== null && params[k] !== ""; })
          .map(function (k) { return encodeURIComponent(k) + "=" + encodeURIComponent(params[k]); }).join("&");
        if (q) url += (url.indexOf("?") >= 0 ? "&" : "?") + q;
      }
      return request("GET", url);
    },
    post: function (url, body) { return request("POST", url, { body: body || {} }); },
    put: function (url, body) { return request("PUT", url, { body: body || {} }); },
    del: function (url, params) {
      var target = url;
      if (params) {
        var q2 = Object.keys(params).filter(function (k) { return params[k] !== undefined && params[k] !== null && params[k] !== ""; })
          .map(function (k) { return encodeURIComponent(k) + "=" + encodeURIComponent(params[k]); }).join("&");
        if (q2) target += (target.indexOf("?") >= 0 ? "&" : "?") + q2;
      }
      return request("DELETE", target);
    },
    // 带 FormData 的 multipart 上传
    upload: function (url, formData) {
      return fetch(API + url, { method: "POST", body: formData }).then(function (resp) {
        return resp.json().catch(function () { return { code: resp.status, msg: "请求失败" }; }).then(function (data) {
          if (!resp.ok) {
            var msg = data && data.detail ? data.detail : (data && data.msg ? data.msg : ("请求失败(" + resp.status + ")"));
            throw new Error(msg);
          }
          return data;
        });
      });
    }
  };

  /* ---------- Toast ---------- */
  function toast(msg, type) {
    type = type || "success";
    var box = document.getElementById("toastBox");
    if (!box) { box = document.createElement("div"); box.id = "toastBox"; document.body.appendChild(box); }
    var t = document.createElement("div");
    t.className = "toast " + type;
    t.textContent = msg;
    box.appendChild(t);
    setTimeout(function () { t.style.opacity = "0"; t.style.transition = "opacity .3s"; }, 2200);
    setTimeout(function () { if (t.parentNode) t.parentNode.removeChild(t); }, 2600);
  }
  var ok = function (m) { toast(m, "success"); };
  var err = function (m) { toast(m || "操作失败", "error"); };
  var info = function (m) { toast(m, "info"); };

  /* 错误统一处理（含 fetch 抛出的 Error） */
  function handleErr(e) {
    err(e && e.message ? e.message : "网络异常，请稍后重试");
    return e;
  }

  /* ---------- 弹窗 ---------- */
  var modalId = 0;
  var _openModals = [];
  function _closeMask(mask) {
    mask.classList.remove("show");
    setTimeout(function () { if (mask.parentNode) mask.parentNode.removeChild(mask); }, 180);
    var i = _openModals.indexOf(mask);
    if (i >= 0) _openModals.splice(i, 1);
  }
  function openModal(opts) {
    var id = "modal_" + (++modalId);
    var mask = document.createElement("div");
    mask.className = "modal-mask show";
    mask.id = id;
    var size = opts.size === "lg" ? " modal-lg" : "";
    var closeBtn = opts.closable === false ? "" : '<button class="modal-close" data-close>×</button>';
    mask.innerHTML =
      '<div class="modal' + size + '">' +
      '<div class="modal-header"><span>' + (opts.title || "") + '</span>' + closeBtn + '</div>' +
      '<div class="modal-body">' + (opts.content || "") + '</div>' +
      (opts.footer !== false ? '<div class="modal-footer">' +
        (opts.cancelText ? '<button class="btn" data-cancel>' + opts.cancelText + '</button>' : "") +
        (opts.okText ? '<button class="btn btn-primary" data-ok>' + opts.okText + '</button>' : "") +
        '</div>' : "") +
      '</div>';
    document.body.appendChild(mask);
    _openModals.push(mask);

    function close() {
      _closeMask(mask);
      if (opts.onClose) opts.onClose();
    }
    mask.addEventListener("click", function (e) {
      if (e.target === mask && opts.closable !== false) close();
    });
    var q = function (s) { return mask.querySelector(s); };
    if (closeBtn) q("[data-close]").onclick = close;
    if (opts.cancelText) q("[data-cancel]").onclick = function () {
      if (opts.onCancel) opts.onCancel(); close();
    };
    if (opts.okText) q("[data-ok]").onclick = function () {
      // 未传 onOk 时默认点击即关闭（如纯展示型弹窗的「关闭」按钮）
      if (opts.onOk) { opts.onOk({ btn: q("[data-ok]"), done: close, el: mask }); }
      else { close(); }
    };
    return { el: mask, close: close };
  }

  /* 关闭当前打开的最上层弹窗 */
  function closeTopModal() {
    var top = _openModals[_openModals.length - 1];
    if (top) { _closeMask(top); }
  }

  /* 确认框 */
  function confirmBox(title, message, onOk, opts) {
    opts = opts || {};
    var d = openModal({
      title: title || "提示",
      content: '<div style="font-size:14px;color:#445;line-height:1.7">' + (message || "确定执行该操作吗？") + '</div>',
      okText: opts.okText || "确定",
      cancelText: "取消",
      onOk: function (h) {
        // 点击确定即关闭确认框，后续异步操作在回调内继续
        h.done();
        if (onOk) onOk();
      },
      onClose: opts.onClose
    });
    return d;
  }

  /* ---------- 个人信息弹窗（学生/管理员通用） ----------
     点击右上角头像下拉中的「个人信息」打开。
     走后端 GET /api/profile（读资料）、POST /api/profile（换头像）。 */
  function openProfileModal() {
    var u = getUser();
    if (!u) return;
    api.get("/api/profile", { user_id: u.user_id }).then(function (res) {
      var d = res.data || {};
      var avatar = avatarUrl(d.avatar || u.avatar);
      var roleText = ROLE_TEXT[d.role] || "用户";
      var m = openModal({
        title: "个人信息", size: "lg", okText: "关闭", cancelText: "",
        content:
          '<div style="display:flex;align-items:center;gap:22px">' +
            '<div style="text-align:center">' +
              '<img id="pmAvatar" class="avatar" style="width:88px;height:88px;border:3px solid #eaf1ff" src="' + avatar + '" alt="头像">' +
              '<div style="margin-top:10px"><button class="btn btn-sm" id="pmChangeBtn">更换头像</button>' +
              '<input type="file" id="pmAvatarFile" accept="image/*" style="display:none"></div>' +
            '</div>' +
            '<div style="flex:1">' +
              '<div style="font-size:18px;font-weight:600">' + esc(d.account || u.account) + '</div>' +
              '<div style="color:#6b7a8f;margin-top:4px">学号/工号：<b>' + esc(d.account || u.account) + '</b></div>' +
              '<div style="margin-top:4px">姓名：<b id="pmRealName">-</b></div>' +
              '<div style="margin-top:14px"><span class="badge badge-blue">' + esc(roleText) + '</span>' +
              '<span class="badge badge-green" style="margin-left:8px">账号状态：正常</span></div>' +
            '</div>' +
          '</div>' +
          '<div style="background:#f7f9fd;border-radius:8px;padding:12px 16px;margin-top:20px;color:#6b7a8f;font-size:13px">' +
            '💡 学号/工号作为登录账号不可修改；头像支持 JPG、PNG、GIF，大小不超过 100MB。' +
          '</div>'
      });

      // 尝试按账号查询学生档案补全姓名（管理员无档案则保持"-"，忽略失败）
      // 兼容新旧后端参数名（旧进程用 user_account，磁盘代码用 account）
      var acct = d.account || u.account;
      api.get("/api/student/archive-by-account", { account: acct, user_account: acct })
        .then(function (r2) {
          var rn = r2.data && r2.data.archive_real_name;
          var el = document.getElementById("pmRealName");
          if (el && rn) el.textContent = rn;
        }).catch(function () {});

      // 更换头像
      var file = m.el.querySelector("#pmAvatarFile");
      m.el.querySelector("#pmChangeBtn").onclick = function () { file.click(); };
      file.onchange = function () {
        var f = file.files[0];
        if (!f) return;
        if (!f.type || f.type.indexOf("image") !== 0) { err("请选择图片文件"); return; }
        if (f.size > 100 * 1024 * 1024) { err("图片过大"); return; }
        var fd = new FormData();
        fd.append("file", f);
        var btn = m.el.querySelector("#pmChangeBtn");
        btn.disabled = true; btn.textContent = "上传中...";
        api.upload("/api/profile?user_id=" + u.user_id, fd).then(function (res2) {
          var path = res2.data && res2.data.avatar;
          if (path) {
            var nu = getUser(); nu.avatar = path; setUser(nu); u = nu;
            var newUrl = avatarUrl(path);
            var img = m.el.querySelector("#pmAvatar");
            if (img) { img.onerror = function () { this.onerror = null; this.src = avatarUrl(""); }; img.src = newUrl; }
            // 同步刷新顶栏头像
            var headImg = document.querySelector("#userTrigger .avatar");
            if (headImg) headImg.src = newUrl;
          }
          ok("头像更新成功");
        }).catch(handleErr).then(function () {
          btn.disabled = false; btn.textContent = "更换头像"; file.value = "";
        });
      };
    }).catch(handleErr);
  }

  /* ---------- 布局渲染（侧边栏 + 顶栏） ----------
     每个页面在 body 中放入 <div id="appShell"></div>，
     调用 renderLayout(menus, {active, title, crumb}) 填充。
     menus: [{group, items:[{key,ico,text,href}]}]  */
  function renderLayout(menus, opts) {
    var u = getUser();
    if (!u) { location.href = "login.html"; return; }
    var shell = document.getElementById("appShell");
    if (!shell) return;

    var roleText = ROLE_TEXT[u.role] || "用户";
    var homeHref = (Number(u.role) === ROLE.ADMIN) ? "admin_home.html" : "student_notices.html";

    var navHtml = "";
    menus.forEach(function (g) {
      if (g.group) navHtml += '<div class="nav-group">' + g.group + "</div>";
      (g.items || []).forEach(function (it) {
        var act = (it.key === opts.active) ? " active" : "";
        navHtml += '<a class="nav-item' + act + '" href="' + (it.href || "javascript:void(0)") + '" data-key="' + it.key + '">' +
          '<span class="ico">' + (it.ico || "") + '</span><span>' + it.text + "</span></a>";
      });
    });

    shell.innerHTML =
      '<div class="app">' +
      '<aside class="sidebar">' +
        '<div class="brand">' +
          '<div class="logo">🎓</div>' +
          '<div class="b-txt"><div class="name">学生档案管理系统</div><div class="sub">Class Archive System</div></div>' +
        '</div>' +
        '<div class="role-tag">' + (Number(u.role) === ROLE.ADMIN ? "🛡 管理员" : "👤 学生") + "</div>" +
        '<nav>' + navHtml + "</nav>" +
      '</aside>' +
      '<div class="main">' +
        '<header class="header">' +
          '<div class="crumb">' + (opts.crumb || opts.title || "") + "</div>" +
          '<div class="right">' +
            '<div class="user" id="userTrigger">' +
              '<img class="avatar" src="' + avatarUrl(u.avatar) + '" alt="avatar" onerror="this.onerror=null;this.src=\'' + avatarUrl("") + '\'">' +
              '<div><div class="u-name">' + esc(u.account || "用户") + '</div><div class="u-role">' + roleText + "</div></div>" +
              '<span style="color:#97a3b4;font-size:12px">▾</span>' +
              '<div class="dropdown" id="userDropdown">' +
                '<a href="' + homeHref + '">🏠 工作台</a>' +
                '<a href="javascript:void(0)" id="profileBtn">👤 个人信息</a>' +
                '<a href="change_password.html">🔑 修改密码</a>' +
                '<a class="danger" id="logoutBtn">🚪 退出登录</a>' +
              '</div>' +
            '</div>' +
          '</div>' +
        '</header>' +
        '<div class="content" id="contentArea">' + (opts.contentHTML || "") + "</div>" +
      '</div>' +
      '</div>';

    // 用户下拉
    var trigger = document.getElementById("userTrigger");
    var dd = document.getElementById("userDropdown");
    trigger.addEventListener("click", function (e) { e.stopPropagation(); dd.classList.toggle("show"); });
    document.addEventListener("click", function (e) {
      if (!trigger.contains(e.target)) dd.classList.remove("show");
    });
    document.getElementById("profileBtn").onclick = function () {
      dd.classList.remove("show");
      openProfileModal();
    };
    document.getElementById("logoutBtn").onclick = function () {
      confirmBox("退出登录", "确定要退出当前账号吗？", function () {
        clearUser();
        location.href = "login.html";
      }, { okText: "退出" });
    };
    return shell;
  }

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  /* ---------- 分页渲染 ---------- */
  function renderPager(container, state, onPage) {
    // state: {page, size, total}
    container.innerHTML = "";
    var total = state.total || 0;
    var page = state.page || 1;
    var size = state.size || 10;
    var pages = Math.max(1, Math.ceil(total / size));
    var html = '<span class="page-info">共 ' + total + ' 条</span>';
    var prevDisabled = page <= 1;
    var nextDisabled = page >= pages;
    html += '<span class="page-num ' + (prevDisabled ? "disabled" : "") + '" data-p="' + (page - 1) + '">‹</span>';
    // 页码窗口
    var start = Math.max(1, page - 2);
    var end = Math.min(pages, start + 4);
    start = Math.max(1, end - 4);
    for (var i = start; i <= end; i++) {
      html += '<span class="page-num' + (i === page ? " cur" : "") + '" data-p="' + i + '">' + i + "</span>";
    }
    html += '<span class="page-num ' + (nextDisabled ? "disabled" : "") + '" data-p="' + (page + 1) + '">›</span>';
    container.innerHTML = html;
    container.querySelectorAll(".page-num").forEach(function (el) {
      var p = parseInt(el.getAttribute("data-p"), 10);
      el.onclick = function () {
        if (el.classList.contains("disabled") || el.classList.contains("cur")) return;
        if (p >= 1 && p <= pages) onPage(p);
      };
    });
  }

  /* 日期格式化 */
  function fmtDate(v) {
    if (!v) return "-";
    var s = String(v);
    s = s.replace("T", " ").slice(0, 19);
    return s;
  }
  function fmtDateShort(v) {
    if (!v) return "-";
    return String(v).slice(0, 10);
  }

  /* ---------- 暴露 ---------- */
  w.CAS = {
    ROLE: ROLE, ROLE_TEXT: ROLE_TEXT,
    getUser: getUser, setUser: setUser, clearUser: clearUser,
    requireLogin: requireLogin, requireRole: requireRole,
    avatarUrl: avatarUrl,
    api: api,
    toast: toast, ok: ok, err: err, info: info, handleErr: handleErr,
    openModal: openModal, confirmBox: confirmBox, closeTopModal: closeTopModal,
    openProfileModal: openProfileModal,
    renderLayout: renderLayout, renderPager: renderPager,
    fmtDate: fmtDate, fmtDateShort: fmtDateShort, esc: esc
  };
})(window);
