// 登录表单提交
document.addEventListener('DOMContentLoaded', function() {
    // 登录表单处理
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;
            
            // 创建FormData对象
            const formData = new FormData();
            formData.append('username', username);
            formData.append('password', password);
            
            // 提交表单
            fetch('/login', {
                method: 'POST',
                body: formData
            })
            .then(response => response.text())
            .then(html => {
                // 如果登录成功，页面会重定向到dashboard
                if (html.includes('dashboard')) {
                    window.location.href = '/dashboard';
                } else {
                    // 更新当前页面以显示错误信息
                    document.body.innerHTML = html;
                }
            })
            .catch(error => {
                console.error('登录失败:', error);
                alert('登录失败，请重试');
            });
        });
    }
    
    // 仪表盘功能
    if (document.querySelector('.dashboard-container')) {
        initDashboard();
    }
});

// 初始化仪表盘功能
function initDashboard() {
    // 隐藏加载动画
    const loader = document.getElementById('loader');
    if (loader) {
        loader.classList.add('hidden');
    }
    
    // 爬取功能
    const crawlBtn = document.getElementById('crawlBtn');
    const keywordInput = document.getElementById('keyword');
    const searchStatus = document.getElementById('searchStatus');
    const dataList = document.getElementById('dataList');
    
    if (crawlBtn && keywordInput && searchStatus && dataList) {
        crawlBtn.addEventListener('click', function() {
            const keyword = keywordInput.value.trim();
            if (!keyword) {
                searchStatus.innerHTML = '<div class="error-message">请输入搜索关键词</div>';
                return;
            }
            
            searchStatus.innerHTML = '<div class="loading"></div> 正在爬取数据...';
            crawlBtn.disabled = true;
            
            // 调用爬虫API
            fetch('/api/crawl', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ keyword: keyword })
            })
            .then(response => response.json())
            .then(result => {
                if (result.success) {
                    searchStatus.innerHTML = '<div class="success-message">爬取成功</div>';
                    // 显示爬取结果
                    displayCrawlResults(result);
                } else {
                    searchStatus.innerHTML = `<div class="error-message">爬取失败: ${result.error}</div>`;
                }
            })
            .catch(error => {
                searchStatus.innerHTML = `<div class="error-message">爬取失败: ${error.message}</div>`;
            })
            .finally(() => {
                crawlBtn.disabled = false;
            });
        });
    }
    
    // 全选功能
    const selectAllBtn = document.getElementById('selectAllBtn');
    if (selectAllBtn) {
        selectAllBtn.addEventListener('click', function() {
            const checkboxes = document.querySelectorAll('.data-item input[type="checkbox"]');
            const isAllChecked = document.querySelectorAll('.data-item input[type="checkbox"]:checked').length === checkboxes.length;
            
            checkboxes.forEach(checkbox => {
                checkbox.checked = !isAllChecked;
            });
        });
    }
    
    // 批量保存功能
    const saveSelectedBtn = document.getElementById('saveSelectedBtn');
    if (saveSelectedBtn) {
        saveSelectedBtn.addEventListener('click', function() {
            const selectedItems = [];
            const checkboxes = document.querySelectorAll('.data-item input[type="checkbox"]:checked');
            
            checkboxes.forEach(checkbox => {
                const dataItem = checkbox.closest('.data-item');
                const keyword = dataItem.querySelector('.data-info h3').textContent;
                const content = dataItem.dataset.content;
                
                selectedItems.push({ keyword, content });
            });
            
            if (selectedItems.length === 0) {
                alert('请选择要保存的数据');
                return;
            }
            
            // 调用保存API
            fetch('/api/save_data', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ data: selectedItems })
            })
            .then(response => response.json())
            .then(result => {
                if (result.success) {
                    alert('数据保存成功');
                    // 清空已保存的数据
                    const checkboxes = document.querySelectorAll('.data-item input[type="checkbox"]:checked');
                    checkboxes.forEach(checkbox => {
                        checkbox.closest('.data-item').remove();
                    });
                } else {
                    alert(`保存失败: ${result.error}`);
                }
            })
            .catch(error => {
                alert(`保存失败: ${error.message}`);
            });
        });
    }
    
    // 数据仓库搜索功能
    const repoSearchBtn = document.getElementById('repoSearchBtn');
    const repoKeyword = document.getElementById('repoKeyword');
    const repoDate = document.getElementById('repoDate');
    const repoList = document.getElementById('repoList');
    
    if (repoSearchBtn && repoKeyword && repoDate && repoList) {
        // 初始加载数据仓库
        loadRepositoryData();
        
        // 搜索按钮点击事件
        repoSearchBtn.addEventListener('click', loadRepositoryData);
        
        // 日期选择器变化事件
        repoDate.addEventListener('change', loadRepositoryData);
        
        // 关键词输入框回车事件
        repoKeyword.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                loadRepositoryData();
            }
        });
    }
    
    // 初始化预览模态框
    initPreviewModal();
    // 初始化侧边栏功能（移动端）
    initSidebar();
}

// 显示爬取结果
function displayCrawlResults(result) {
    const dataList = document.getElementById('dataList');
    if (!dataList) return;
    
    // 清空现有数据
    dataList.innerHTML = '';
    
    // 遍历所有搜索结果
    result.data.forEach((item, index) => {
        // 创建数据项
        const dataItem = document.createElement('div');
        dataItem.className = 'data-item';
        
        // 构建完整内容
        let fullContent = `${item.title}\n\n${item.summary}\n\n来源: ${item.source || '未知'}\n链接: ${item.url}`;
        dataItem.dataset.content = fullContent;
        dataItem.dataset.url = item.url;
        
        // 预览内容
        let previewContent = item.summary || item.title;
        if (previewContent.length > 200) {
            previewContent = previewContent.substring(0, 200) + '...';
        }
        
        // 添加到数据列表
        dataItem.innerHTML = `
            <div style="display: flex; gap: 1rem; align-items: flex-start;">
                <input type="checkbox" style="margin-top: 0.5rem; transform: scale(1.2); cursor: pointer;">
                <div class="data-info" style="flex: 1;">
                    <h3 style="color: var(--primary-color); transition: color var(--transition-normal); cursor: pointer; display: flex; align-items: center; gap: 0.5rem;">
                        <i class="fas fa-link" style="font-size: 0.875rem; opacity: 0.7;"></i>
                        ${item.title}
                    </h3>
                    <p style="color: var(--text-secondary); line-height: 1.6; margin: 0.5rem 0;">${previewContent}</p>
                    <div class="data-meta">
                        <span style="display: flex; align-items: center; gap: 0.25rem;"><i class="fas fa-globe"></i> ${item.source || '未知'}</span>
                        <span style="display: flex; align-items: center; gap: 0.25rem;"><i class="fas fa-clock"></i> ${new Date().toLocaleString()}</span>
                        <span style="display: flex; align-items: center; gap: 0.25rem;"><i class="fas fa-tag"></i> ${item.type}</span>
                        <a href="${item.url}" class="result-url" target="_blank" style="color: var(--primary-color); text-decoration: none; transition: color var(--transition-normal); display: flex; align-items: center; gap: 0.25rem;">
                            <i class="fas fa-external-link-alt"></i> 查看原文
                        </a>
                    </div>
                </div>
                <div class="data-actions-item" style="display: flex; gap: 0.5rem; align-items: flex-start;">
                    <button class="preview-btn btn btn-secondary" style="font-size: 0.75rem; padding: 0.375rem 0.75rem; display: flex; align-items: center; gap: 0.25rem;">
                        <i class="fas fa-eye"></i> 预览
                    </button>
                </div>
            </div>
        `;
        
        // 添加预览按钮事件
        const previewBtn = dataItem.querySelector('.preview-btn');
        if (previewBtn) {
            previewBtn.addEventListener('click', function() {
                showPreview(fullContent, item.url);
            });
        }
        
        // 添加上下文菜单效果
        dataItem.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-2px)';
        });
        
        dataItem.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
        
        // 添加到数据列表
        dataList.appendChild(dataItem);
    });
    
    // 显示结果数量
    searchStatus.innerHTML = `<div class="search-status success">爬取成功，找到 ${result.data.length} 条结果</div>`;
}

// 解析URL获取域名
function getDomainFromUrl(url) {
    try {
        const urlObj = new URL(url);
        return urlObj.hostname;
    } catch (error) {
        // 如果URL解析失败，返回原URL
        return url;
    }
}

// 加载数据仓库数据
function loadRepositoryData() {
    const repoKeyword = document.getElementById('repoKeyword');
    const repoDate = document.getElementById('repoDate');
    const repoList = document.getElementById('repoList');
    
    if (!repoKeyword || !repoDate || !repoList) return;
    
    const keyword = repoKeyword.value.trim();
    const date = repoDate.value;
    
    repoList.innerHTML = '<div style="display: flex; justify-content: center; align-items: center; gap: 0.5rem; padding: 2rem; color: var(--text-secondary);"><div class="loader-spinner" style="width: 1.5rem; height: 1.5rem; border-width: 2px;"></div> 正在加载数据...</div>';
    
    // 构建查询参数
    let queryParams = [];
    if (keyword) {
        queryParams.push(`keyword=${encodeURIComponent(keyword)}`);
    }
    if (date) {
        queryParams.push(`date=${date}`);
    }
    
    const url = `/api/data_repository${queryParams.length ? '?' + queryParams.join('&') : ''}`;
    
    // 调用API
    fetch(url)
    .then(response => response.json())
    .then(result => {
        if (result.success) {
            if (result.data.length === 0) {
                repoList.innerHTML = '<div class="no-data"><i class="fas fa-database"></i><p>暂无数据</p></div>';
                return;
            }
            
            // 显示数据
            let html = '';
            result.data.forEach(item => {
                // 截取内容预览
                let previewContent = item.content;
                if (previewContent.length > 200) {
                    previewContent = previewContent.substring(0, 200) + '...';
                }
                
                // 去除HTML标签
                previewContent = previewContent.replace(/<[^>]*>/g, '');
                
                // 解析域名
                const domain = getDomainFromUrl(item.source);
                
                html += `
                    <div class="repo-item">
                        <div style="display: flex; flex-direction: column; gap: 0.75rem;">
                            <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem;">
                                <div style="display: flex; align-items: flex-start; gap: 0.75rem;">
                                    <input type="checkbox" class="repo-checkbox" data-id="${item.id}" data-source="${item.source}" style="margin-top: 0.5rem; transform: scale(1.2); cursor: pointer;">
                                    <div>
                                        <h3 style="color: var(--primary-color); display: flex; align-items: center; gap: 0.5rem; margin: 0;">
                                            <i class="fas fa-tag"></i> ${item.keyword}
                                        </h3>
                                        <div style="display: flex; align-items: center; gap: 0.25rem; color: var(--text-muted); font-size: 0.75rem; margin-top: 0.25rem;">
                                            <i class="fas fa-link" style="font-size: 0.625rem;"></i>
                                            <span style="background: var(--bg-secondary); padding: 0.125rem 0.375rem; border-radius: 0.125rem; border: 1px solid var(--border-color);">${domain}</span>
                                        </div>
                                    </div>
                                </div>
                                <div style="display: flex; gap: 0.5rem; flex-shrink: 0;">
                                    <button class="preview-btn btn btn-secondary" data-content="${escapeHtml(item.content)}" style="font-size: 0.75rem; padding: 0.375rem 0.75rem; display: flex; align-items: center; gap: 0.25rem;">
                                        <i class="fas fa-eye"></i> 预览
                                    </button>
                                    <button class="single-crawl-btn btn btn-warning" data-id="${item.id}" data-source="${item.source}" style="font-size: 0.75rem; padding: 0.375rem 0.75rem; display: flex; align-items: center; gap: 0.25rem;">
                                        <i class="fas fa-download"></i> 采集
                                    </button>
                                    <button class="sniff-btn btn btn-info" data-source="${item.source}" style="font-size: 0.75rem; padding: 0.375rem 0.75rem; display: flex; align-items: center; gap: 0.25rem;">
                                        <i class="fas fa-search"></i> 嗅探
                                    </button>
                                </div>
                            </div>
                            <p style="color: var(--text-secondary); line-height: 1.6; margin: 0;">${previewContent}</p>
                            <div class="repo-meta" style="display: flex; flex-wrap: wrap; gap: 1rem;">
                                <span style="display: flex; align-items: center; gap: 0.25rem; color: var(--text-muted); font-size: 0.75rem;">
                                    <i class="fas fa-globe"></i> ${item.source}
                                </span>
                                <span style="display: flex; align-items: center; gap: 0.25rem; color: var(--text-muted); font-size: 0.75rem;">
                                    <i class="fas fa-clock"></i> ${new Date(item.created_at).toLocaleString()}
                                </span>
                                <span style="display: flex; align-items: center; gap: 0.25rem; color: var(--text-muted); font-size: 0.75rem;">
                                    <i class="fas fa-file-alt"></i> ${item.content.length} 字符
                                </span>
                                <span style="display: flex; align-items: center; gap: 0.25rem; color: var(--text-muted); font-size: 0.75rem;">
                                    <i class="fas fa-circle" style="font-size: 0.5rem; color: ${item.status === '已处理' ? 'var(--success-color)' : 'var(--info-color)'};"></i> ${item.status}
                                </span>
                                ${item.rule_name ? `
                                <div class="rule-name-container" style="position: relative; display: inline-block;">
                                    <span class="rule-name" style="display: flex; align-items: center; gap: 0.25rem; color: green; font-size: 0.75rem; cursor: pointer;">
                                        <i class="fas fa-cogs"></i> ${escapeHtml(item.rule_name)}
                                    </span>
                                    <div class="rule-dropdown" data-item-id="${item.id}" style="position: absolute; top: 100%; left: 0; background: white; border: 1px solid #ddd; border-radius: 4px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); z-index: 1000; display: none;">
                                        <div class="dropdown-item" data-action="view" style="padding: 8px 12px; cursor: pointer; color: #333;">
                                            <i class="fas fa-info-circle"></i> 查看详细信息
                                        </div>
                                        <div class="dropdown-item" data-action="edit" style="padding: 8px 12px; cursor: pointer; color: #333;">
                                            <i class="fas fa-pencil-alt"></i> 编辑规则绑定
                                        </div>
                                    </div>
                                </div>
                                ` : ''}
                            </div>
                        </div>
                    </div>
                `;
            });
            
            repoList.innerHTML = html;
            
            // 添加批量采集按钮事件
            const crawlSelectedBtn = document.getElementById('crawlSelectedBtn');
            if (crawlSelectedBtn) {
                crawlSelectedBtn.addEventListener('click', function() {
                    const selectedItems = document.querySelectorAll('.repo-checkbox:checked');
                    if (selectedItems.length === 0) {
                        alert('请至少选择一条数据进行采集');
                        return;
                    }
                    
                    // 获取选中的数据ID列表
                    const ids = Array.from(selectedItems).map(checkbox => checkbox.getAttribute('data-id'));
                    
                    // 调用批量采集API
                    crawlBatchData(ids);
                });
            }
            
            // 添加预览按钮事件
            const previewBtns = repoList.querySelectorAll('.preview-btn');
            previewBtns.forEach(btn => {
                btn.addEventListener('click', function() {
                    const content = this.getAttribute('data-content');
                    showPreview(unescapeHtml(content));
                });
            });
            
            // 添加单条采集按钮事件
            const crawlBtns = repoList.querySelectorAll('.single-crawl-btn');
            crawlBtns.forEach(btn => {
                btn.addEventListener('click', function() {
                    const id = this.getAttribute('data-id');
                    // 调用单条采集API
                    crawlSingleData(id);
                });
            });
            
            // 添加嗅探按钮事件
            const sniffBtns = repoList.querySelectorAll('.sniff-btn');
            sniffBtns.forEach(btn => {
                btn.addEventListener('click', function() {
                    // 从data属性中获取URL
                    const url = this.getAttribute('data-source');
                    if (!url) {
                        alert('获取URL失败');
                        return;
                    }
                    
                    // 显示嗅探任务窗口
                    showSniffTaskModal();
                    
                    // 调用嗅探API
                    fetch('/api/sniff', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify({ url: url })
                    })
                    .then(response => response.json())
                    .then(data => {
                        if (data.success) {
                            // 隐藏任务窗口
                            hideSniffTaskModal();
                            // 显示规则编辑界面
                            showRuleEditModal(data.data);
                        } else {
                            // 隐藏任务窗口
                            hideSniffTaskModal();
                            alert('嗅探失败: ' + data.error);
                        }
                    })
                    .catch(error => {
                        // 隐藏任务窗口
                        hideSniffTaskModal();
                        alert('嗅探失败: ' + error.message);
                    })
                    .finally(() => {
                        // 恢复按钮状态
                        btn.disabled = false;
                        btn.innerHTML = '<i class="fas fa-search"></i> 嗅探';
                    });
                });
            });
            
            // 添加规则名称点击事件
            const ruleNames = repoList.querySelectorAll('.rule-name');
            ruleNames.forEach(name => {
                name.addEventListener('click', function(e) {
                    e.stopPropagation();
                    
                    // 关闭所有其他下拉菜单
                    document.querySelectorAll('.rule-dropdown').forEach(dropdown => {
                        dropdown.style.display = 'none';
                    });
                    
                    // 显示当前下拉菜单
                    const dropdown = this.nextElementSibling;
                    if (dropdown) {
                        dropdown.style.display = dropdown.style.display === 'block' ? 'none' : 'block';
                    }
                });
            });
            
            // 添加下拉菜单项点击事件
            const dropdownItems = repoList.querySelectorAll('.dropdown-item');
            dropdownItems.forEach(item => {
                item.addEventListener('click', function(e) {
                    e.stopPropagation();
                    
                    const dropdown = this.closest('.rule-dropdown');
                    const itemId = dropdown ? dropdown.getAttribute('data-item-id') : null;
                    const action = this.getAttribute('data-action');
                    
                    if (!itemId) return;
                    
                    if (action === 'view') {
                        // 查看规则详细信息
                        viewRuleDetails(itemId);
                    } else if (action === 'edit') {
                        // 编辑规则绑定
                        editRuleBinding(itemId);
                    }
                    
                    // 关闭下拉菜单
                    if (dropdown) {
                        dropdown.style.display = 'none';
                    }
                });
            });
        
            // 点击页面其他地方关闭下拉菜单
            document.addEventListener('click', function() {
                document.querySelectorAll('.rule-dropdown').forEach(dropdown => {
                    dropdown.style.display = 'none';
                });
            });
        }
    })
    .catch(error => {
        repoList.innerHTML = `<div class="no-data"><i class="fas fa-exclamation-circle" style="color: var(--danger-color);"></i><p>加载失败: ${error.message}</p></div>`;
    });
}

// 查看规则详细信息
function viewRuleDetails(itemId) {
    // 首先获取该数据项的详细信息，包括rule_id
    fetch(`/api/data_repository/${itemId}`)
    .then(response => response.json())
    .then(data => {
        if (data.success && data.data.rule_id) {
            const ruleId = data.data.rule_id;
            
            // 获取规则详细信息
            fetch(`/api/rule_management/${ruleId}`)
            .then(response => response.json())
            .then(ruleData => {
                if (ruleData.success) {
                    const rule = ruleData.rule;
                    
                    // 创建规则详情弹窗
                    const modal = document.createElement('div');
                    modal.className = 'modal show';
                    modal.innerHTML = `
                        <div class="modal-content show">
                            <div class="modal-header">
                                <h3>规则详细信息</h3>
                                <button class="modal-close" onclick="this.closest('.modal').remove()">
                                    <i class="fas fa-times"></i>
                                </button>
                            </div>
                            <div class="modal-body">
                                <div class="form-group">
                                    <label>规则名称:</label>
                                    <input type="text" value="${escapeHtml(rule.name)}" class="form-control" readonly>
                                </div>
                                <div class="form-group">
                                    <label>域名:</label>
                                    <input type="text" value="${escapeHtml(rule.url)}" class="form-control" readonly>
                                </div>
                                <div class="form-group">
                                    <label>标题XPath:</label>
                                    <input type="text" value="${escapeHtml(rule.title_xpath || '')}" class="form-control" readonly>
                                </div>
                                <div class="form-group">
                                    <label>内容XPath:</label>
                                    <input type="text" value="${escapeHtml(rule.content_xpath || '')}" class="form-control" readonly>
                                </div>
                                <div class="form-group">
                                    <label>创建时间:</label>
                                    <input type="text" value="${new Date(rule.created_at).toLocaleString()}" class="form-control" readonly>
                                </div>
                            </div>
                            <div class="modal-footer">
                                <button class="btn btn-secondary" onclick="this.closest('.modal').remove()">关闭</button>
                            </div>
                        </div>
                    `;
                    document.body.appendChild(modal);
                } else {
                    alert('获取规则详情失败: ' + ruleData.error);
                }
            })
            .catch(error => {
                alert('获取规则详情失败: ' + error.message);
            });
        } else {
            alert('该数据未绑定规则或获取数据失败');
        }
    })
    .catch(error => {
        alert('获取数据失败: ' + error.message);
    });
}

// 编辑规则绑定
function editRuleBinding(itemId) {
    // 获取所有可用规则
    fetch('/api/available_rules')
    .then(response => response.json())
    .then(rulesData => {
        if (rulesData.success) {
            const rules = rulesData.rules;
            
            // 获取当前数据项信息
            fetch(`/api/data_repository/${itemId}`)
            .then(response => response.json())
            .then(itemData => {
                if (itemData.success) {
                    const item = itemData.data;
                    
                    // 创建规则绑定编辑弹窗
                    const modal = document.createElement('div');
                    modal.className = 'modal show';
                    modal.innerHTML = `
                        <div class="modal-content show">
                            <div class="modal-header">
                                <h3>编辑规则绑定</h3>
                                <button class="modal-close" onclick="this.closest('.modal').remove()">
                                    <i class="fas fa-times"></i>
                                </button>
                            </div>
                            <div class="modal-body">
                                <div class="form-group">
                                    <label>选择规则:</label>
                                    <select id="ruleSelect" class="form-control">
                                        <option value="">-- 取消绑定 --</option>
                                        ${rules.map(rule => `
                                            <option value="${rule.id}" ${item.rule_id == rule.id ? 'selected' : ''}>
                                                ${escapeHtml(rule.name)} (${escapeHtml(rule.domain)})
                                            </option>
                                        `).join('')}
                                    </select>
                                </div>
                            </div>
                            <div class="modal-footer">
                                <button class="btn btn-secondary" onclick="this.closest('.modal').remove()">取消</button>
                                <button class="btn btn-primary" onclick="saveRuleBinding(${itemId})">保存</button>
                            </div>
                        </div>
                    `;
                    document.body.appendChild(modal);
                } else {
                    alert('获取数据失败: ' + itemData.error);
                }
            })
            .catch(error => {
                alert('获取数据失败: ' + error.message);
            });
        } else {
            alert('获取可用规则失败: ' + rulesData.error);
        }
    })
    .catch(error => {
        alert('获取可用规则失败: ' + error.message);
    });
}

// 保存规则绑定
function saveRuleBinding(itemId) {
    const ruleSelect = document.getElementById('ruleSelect');
    if (!ruleSelect) return;
    
    const ruleId = ruleSelect.value;
    
    fetch(`/api/data_repository/${itemId}/update_rule`, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ rule_id: ruleId ? parseInt(ruleId) : null })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert('规则绑定更新成功');
            // 重新加载数据仓库
            loadDataRepository();
            // 关闭弹窗
            const modal = ruleSelect.closest('.modal');
            if (modal) {
                modal.remove();
            }
        } else {
            alert('规则绑定更新失败: ' + data.error);
        }
    })
    .catch(error => {
        alert('规则绑定更新失败: ' + error.message);
    });
}

// 单条采集函数
function crawlSingleData(id) {
    // 显示采集进度
    showCrawlProgress();
    
    // 调用单条采集API
    fetch('/api/crawl_single', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ id: id })
    })
    .then(response => response.json())
    .then(data => {
        // 隐藏采集进度
        hideCrawlProgress();
        
        if (data.success) {
            // 显示采集结果简报
            // 根据API返回结构的不同，正确获取结果数据
            const result = {
                total: 1,
                success: 1,
                failed: 0,
                details: {
                    failed: []
                }
            };
            showCrawlResult(result);
            // 重新加载数据仓库
            loadRepositoryData();
        } else {
            alert('采集失败: ' + data.error);
        }
    })
    .catch(error => {
        // 隐藏采集进度
        hideCrawlProgress();
        alert('采集失败: ' + error.message);
    });
}

// 批量采集函数
function crawlBatchData(ids) {
    // 显示采集进度
    showCrawlProgress();
    
    // 调用批量采集API
    fetch('/api/crawl_batch', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ ids: ids })
    })
    .then(response => response.json())
    .then(data => {
        // 隐藏采集进度
        hideCrawlProgress();
        
        if (data.success) {
            // 显示采集结果简报
            // 根据API返回结构的不同，正确获取结果数据
            const result = {
                total: data.results.success_count + data.results.failed_count,
                success: data.results.success_count,
                failed: data.results.failed_count,
                details: {
                    failed: data.results.details.filter(item => item.status === 'failed')
                }
            };
            showCrawlResult(result);
            // 重新加载数据仓库
            loadRepositoryData();
        } else {
            alert('批量采集失败: ' + data.error);
        }
    })
    .catch(error => {
        // 隐藏采集进度
        hideCrawlProgress();
        alert('批量采集失败: ' + error.message);
    });
}

// 显示采集进度
function showCrawlProgress() {
    // 创建进度提示元素
    let progressDiv = document.getElementById('crawlProgress');
    if (!progressDiv) {
        progressDiv = document.createElement('div');
        progressDiv.id = 'crawlProgress';
        progressDiv.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.7);
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            z-index: 9999;
            color: white;
            font-size: 1.2rem;
        `;
        
        // 添加加载动画
        const spinner = document.createElement('div');
        spinner.style.cssText = `
            border: 4px solid rgba(255, 255, 255, 0.3);
            border-top: 4px solid white;
            border-radius: 50%;
            width: 50px;
            height: 50px;
            animation: spin 1s linear infinite;
            margin-bottom: 20px;
        `;
        
        // 添加动画样式
        const style = document.createElement('style');
        style.textContent = `
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
        `;
        document.head.appendChild(style);
        
        progressDiv.appendChild(spinner);
        progressDiv.appendChild(document.createTextNode('正在采集数据，请稍候...'));
        document.body.appendChild(progressDiv);
    }
    
    progressDiv.style.display = 'flex';
}

// 隐藏采集进度
function hideCrawlProgress() {
    const progressDiv = document.getElementById('crawlProgress');
    if (progressDiv) {
        progressDiv.style.display = 'none';
    }
}

// 显示采集结果简报
function showCrawlResult(result) {
    // 创建结果简报元素
    let resultDiv = document.getElementById('crawlResult');
    if (!resultDiv) {
        resultDiv = document.createElement('div');
        resultDiv.id = 'crawlResult';
        resultDiv.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.7);
            display: flex;
            justify-content: center;
            align-items: center;
            z-index: 9999;
        `;
        
        // 创建结果内容
        const resultContent = document.createElement('div');
        resultContent.style.cssText = `
            background: white;
            padding: 2rem;
            border-radius: 8px;
            max-width: 600px;
            width: 90%;
            max-height: 80vh;
            overflow-y: auto;
        `;
        
        resultDiv.appendChild(resultContent);
        document.body.appendChild(resultDiv);
    }
    
    // 更新结果内容
    const resultContent = resultDiv.querySelector('div');
    if (resultContent) {
        let html = `
            <h3 style="color: #333; margin-top: 0; border-bottom: 2px solid #007bff; padding-bottom: 0.5rem;">采集任务结果简报</h3>
            <div style="margin: 1rem 0;">
                <div style="margin-bottom: 0.5rem;">总任务数: <strong>${result.total}</strong></div>
                <div style="margin-bottom: 0.5rem; color: #28a745;">成功: <strong>${result.success}</strong></div>
                <div style="margin-bottom: 0.5rem; color: #dc3545;">失败: <strong>${result.failed}</strong></div>
            </div>
        `;
        
        // 显示失败详情
        if (result.failed > 0 && result.details && result.details.failed) {
            html += `
                <div style="margin: 1rem 0;">
                    <h4 style="color: #dc3545;">失败详情</h4>
                    <ul style="list-style-type: none; padding-left: 0; margin: 0;">
            `;
            
            result.details.failed.forEach(item => {
                html += `<li style="margin-bottom: 0.5rem; padding: 0.5rem; background: #f8d7da; border-radius: 4px;">${item.id}: ${item.error}</li>`;
            });
            
            html += `
                    </ul>
                </div>
            `;
        }
        
        // 添加关闭按钮
        html += `
            <div style="text-align: right; margin-top: 1rem;">
                <button onclick="hideCrawlResult()" style="padding: 0.5rem 1rem; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer;">关闭</button>
            </div>
        `;
        
        resultContent.innerHTML = html;
    }
    
    resultDiv.style.display = 'flex';
}

// 隐藏采集结果简报
function hideCrawlResult() {
    const resultDiv = document.getElementById('crawlResult');
    if (resultDiv) {
        resultDiv.style.display = 'none';
    }
}

// 初始化预览模态框
function initPreviewModal() {
    const modal = document.getElementById('previewModal');
    const closeBtn = document.querySelector('.close');
    const closeModalBtn = document.getElementById('closeModal');
    
    if (modal && closeBtn) {
        // 关闭按钮点击事件
        closeBtn.addEventListener('click', function() {
            modal.classList.remove('show');
            modal.querySelector('.modal-content').classList.remove('show');
            // 等待动画完成后隐藏
            setTimeout(() => {
                modal.style.display = 'none';
            }, 300);
        });
        
        // 关闭模态框按钮
        if (closeModalBtn) {
            closeModalBtn.addEventListener('click', function() {
                modal.classList.remove('show');
                modal.querySelector('.modal-content').classList.remove('show');
                // 等待动画完成后隐藏
                setTimeout(() => {
                    modal.style.display = 'none';
                }, 300);
            });
        }
        
        // 点击模态框外部关闭
        window.addEventListener('click', function(e) {
            if (e.target === modal) {
                modal.classList.remove('show');
                modal.querySelector('.modal-content').classList.remove('show');
                // 等待动画完成后隐藏
                setTimeout(() => {
                    modal.style.display = 'none';
                }, 300);
            }
        });
    }
}

// 显示预览内容
function showPreview(content, url = '') {
    const modal = document.getElementById('previewModal');
    const previewContent = document.getElementById('previewContent');
    const modalFooter = document.querySelector('.modal-footer');
    const visitWebBtn = document.getElementById('visitWebBtn');
    
    if (modal && previewContent) {
        // 去除HTML标签或保持格式
        previewContent.textContent = content;
        
        // 更新访问网页按钮
        if (visitWebBtn) {
            if (url && url !== '#') {
                visitWebBtn.style.display = 'inline-flex';
                visitWebBtn.onclick = function() {
                    window.open(url, '_blank');
                };
            } else {
                visitWebBtn.style.display = 'none';
            }
        }
        
        // 显示模态框（添加动画效果）
        modal.style.display = 'block';
        // 等待下一个动画帧添加类名，确保动画触发
        setTimeout(() => {
            modal.classList.add('show');
            modal.querySelector('.modal-content').classList.add('show');
        }, 10);
    }
}

// HTML转义
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// HTML反转义
function unescapeHtml(html) {
    const div = document.createElement('div');
    div.innerHTML = html;
    return div.textContent || div.innerText;
}

// 初始化侧边栏功能（移动端）
function initSidebar() {
    const sidebarToggle = document.getElementById('sidebarToggle');
    const sidebar = document.querySelector('.dashboard-sidebar');
    const sidebarOverlay = document.getElementById('sidebarOverlay');
    
    if (sidebarToggle && sidebar) {
        // 侧边栏开关按钮点击事件
        sidebarToggle.addEventListener('click', function() {
            sidebar.classList.toggle('open');
            if (sidebarOverlay) {
                sidebarOverlay.classList.toggle('visible');
                sidebarOverlay.classList.toggle('hidden');
            }
        });
        
        // 侧边栏关闭按钮点击事件（如果存在）
        const sidebarClose = document.querySelector('.sidebar-close');
        if (sidebarClose) {
            sidebarClose.addEventListener('click', function() {
                sidebar.classList.remove('open');
                if (sidebarOverlay) {
                    sidebarOverlay.classList.remove('visible');
                    sidebarOverlay.classList.add('hidden');
                }
            });
        }
        
        // 侧边栏遮罩点击事件
        if (sidebarOverlay) {
            sidebarOverlay.addEventListener('click', function() {
                sidebar.classList.remove('open');
                sidebarOverlay.classList.remove('visible');
                sidebarOverlay.classList.add('hidden');
            });
        }
        
        // 窗口大小变化时自动关闭侧边栏
        window.addEventListener('resize', function() {
            if (window.innerWidth > 768) {
                sidebar.classList.remove('open');
                if (sidebarOverlay) {
                    sidebarOverlay.classList.remove('visible');
                    sidebarOverlay.classList.add('hidden');
                }
            }
        });
    }
}

// 显示嗅探任务窗口
function showSniffTaskModal() {
    const modal = document.getElementById('sniffTaskModal');
    if (modal) {
        modal.style.display = 'flex';
        // 添加动画类
        setTimeout(() => {
            modal.classList.add('show');
            modal.querySelector('.modal-content').classList.add('show');
        }, 10);
    }
}

// 隐藏嗅探任务窗口
function hideSniffTaskModal() {
    const modal = document.getElementById('sniffTaskModal');
    if (modal) {
        const content = modal.querySelector('.modal-content');
        modal.classList.remove('show');
        content.classList.remove('show');
        // 等待动画完成后隐藏
        setTimeout(() => {
            modal.style.display = 'none';
        }, 300);
    }
}

// 显示规则编辑模态框
function showRuleEditModal(ruleData) {
    const modal = document.getElementById('ruleEditModal');
    if (modal) {
        // 填充表单数据
        document.getElementById('domain').value = ruleData.domain;
        document.getElementById('titleXpath').value = ruleData.title_xpath;
        document.getElementById('contentXpath').value = ruleData.content_xpath;
        
        // 默认规则名称为域名
        document.getElementById('ruleName').value = ruleData.domain;
        
        modal.style.display = 'flex';
        // 添加动画类
        setTimeout(() => {
            modal.classList.add('show');
            modal.querySelector('.modal-content').classList.add('show');
        }, 10);
    }
}

// 隐藏规则编辑模态框
function hideRuleEditModal() {
    const modal = document.getElementById('ruleEditModal');
    if (modal) {
        const content = modal.querySelector('.modal-content');
        modal.classList.remove('show');
        content.classList.remove('show');
        // 等待动画完成后隐藏
        setTimeout(() => {
            modal.style.display = 'none';
        }, 300);
    }
}

// 初始化规则编辑模态框
function initRuleEditModal() {
    const modal = document.getElementById('ruleEditModal');
    const closeBtn = document.getElementById('ruleEditClose');
    const cancelBtn = document.getElementById('cancelSaveRule');
    const saveBtn = document.getElementById('saveRule');
    
    if (modal && closeBtn) {
        // 关闭按钮点击事件
        closeBtn.addEventListener('click', hideRuleEditModal);
        
        // 点击模态框外部关闭
        window.addEventListener('click', function(event) {
            if (event.target === modal) {
                hideRuleEditModal();
            }
        });
        
        // 取消按钮点击事件
        if (cancelBtn) {
            cancelBtn.addEventListener('click', hideRuleEditModal);
        }
        
        // 保存按钮点击事件
        if (saveBtn) {
            saveBtn.addEventListener('click', function() {
                const ruleName = document.getElementById('ruleName').value;
                const domain = document.getElementById('domain').value;
                const titleXpath = document.getElementById('titleXpath').value;
                const contentXpath = document.getElementById('contentXpath').value;
                
                if (!ruleName.trim()) {
                    alert('请输入规则名称');
                    return;
                }
                
                if (!titleXpath.trim() || !contentXpath.trim()) {
                    alert('请填写完整的XPath规则');
                    return;
                }
                
                // 发送保存规则请求
                fetch('/api/save_rule', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        domain: domain,
                        rule_name: ruleName,
                        title_xpath: titleXpath,
                        content_xpath: contentXpath,
                        headers: {}
                    })
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        alert('规则保存成功！');
                        hideRuleEditModal();
                        // 刷新页面或更新规则列表
                        window.location.reload();
                    } else {
                        alert('规则保存失败: ' + data.error);
                    }
                })
                .catch(error => {
                    alert('规则保存失败: ' + error.message);
                });
            });
        }
    }
}

// 初始化所有模态框
function initAllModals() {
    // 初始化预览模态框（如果已经存在）
    if (typeof initPreviewModal === 'function') {
        initPreviewModal();
    }
    
    // 初始化规则编辑模态框
    initRuleEditModal();
    
    // 初始化规则管理模态框
    initRuleManagementModal();
    
    // 初始化嗅探任务窗口关闭按钮
    const sniffTaskClose = document.getElementById('sniffTaskClose');
    if (sniffTaskClose) {
        sniffTaskClose.addEventListener('click', hideSniffTaskModal);
    }
}

// 页面加载完成后初始化
window.addEventListener('DOMContentLoaded', function() {
    initAllModals();
    // 初始化规则库管理功能
    initRuleManagement();
    
    // 初始化深采内容管理功能
    initDetailsManagement();
});

// 初始化规则库管理功能
function initRuleManagement() {
    // 检查是否在仪表盘页面
    if (document.querySelector('.dashboard-container')) {
        // 加载规则列表
        loadRuleList();
        
        // 添加规则按钮事件
        const addRuleBtn = document.getElementById('addRuleBtn');
        if (addRuleBtn) {
            addRuleBtn.addEventListener('click', function() {
                openRuleModal('add');
            });
        }
        
        // 批量删除按钮事件
        const batchDeleteBtn = document.getElementById('batchDeleteBtn');
        if (batchDeleteBtn) {
            batchDeleteBtn.addEventListener('click', batchDeleteRules);
        }
    }
}

// 加载规则列表
function loadRuleList() {
    const ruleList = document.getElementById('ruleList');
    if (!ruleList) return;
    
    // 显示加载状态
    ruleList.innerHTML = '<div class="loading">正在加载规则列表...</div>';
    
    // 调用API获取规则列表
    fetch('/api/rule_management')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                displayRuleList(data.rules);
            } else {
                ruleList.innerHTML = '<div class="error-message">加载规则列表失败: ' + data.error + '</div>';
            }
        })
        .catch(error => {
            ruleList.innerHTML = '<div class="error-message">加载规则列表失败: ' + error.message + '</div>';
        });
}

// 显示规则列表
function displayRuleList(rules) {
    const ruleList = document.getElementById('ruleList');
    if (!ruleList) return;
    
    if (rules.length === 0) {
        ruleList.innerHTML = '<div class="no-data"><i class="fas fa-cogs"></i><p>暂无规则</p></div>';
        return;
    }
    
    let html = '<table class="rule-table"><thead><tr><th><input type="checkbox" id="selectAllRules"></th><th>规则名称</th><th>URL</th><th>标题XPath</th><th>内容XPath</th><th>分类</th><th>创建时间</th><th>操作</th></tr></thead><tbody>';
    
    rules.forEach(rule => {
        html += `
            <tr>
                <td><input type="checkbox" class="rule-checkbox" data-id="${rule.id}"></td>
                <td>${escapeHtml(rule.name)}</td>
                <td class="url-cell">${escapeHtml(rule.url)}</td>
                <td class="xpath-cell">${escapeHtml(rule.title_xpath || '')}</td>
                <td class="xpath-cell">${escapeHtml(rule.content_xpath || '')}</td>
                <td>${escapeHtml(rule.category || '')}</td>
                <td>${new Date(rule.created_at).toLocaleString()}</td>
                <td class="action-buttons">
                    <button class="btn btn-sm btn-primary" onclick="editRule(${rule.id})" title="编辑">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn btn-sm btn-danger" onclick="deleteRule(${rule.id})" title="删除">
                        <i class="fas fa-trash"></i>
                    </button>
                    <button class="btn btn-sm btn-secondary" onclick="copyRule(${rule.id})" title="复制">
                        <i class="fas fa-copy"></i>
                    </button>
                </td>
            </tr>
        `;
    });
    
    html += '</tbody></table>';
    ruleList.innerHTML = html;
    
    // 绑定全选/取消全选事件
    const selectAllCheckbox = document.getElementById('selectAllRules');
    if (selectAllCheckbox) {
        selectAllCheckbox.addEventListener('change', function() {
            const checkboxes = document.querySelectorAll('.rule-checkbox');
            checkboxes.forEach(checkbox => {
                checkbox.checked = selectAllCheckbox.checked;
            });
            updateBatchDeleteButton();
        });
    }
    
    // 绑定单个复选框事件
    const checkboxes = document.querySelectorAll('.rule-checkbox');
    checkboxes.forEach(checkbox => {
        checkbox.addEventListener('change', updateBatchDeleteButton);
    });
}

// 初始化规则管理模态框
function initRuleManagementModal() {
    const modal = document.getElementById('ruleManagementModal');
    const ruleManagementClose = document.getElementById('ruleManagementClose');
    const cancelRuleManagement = document.getElementById('cancelRuleManagement');
    const submitRuleManagement = document.getElementById('submitRuleManagement');
    
    if (!modal) return;
    
    // 关闭按钮事件
    if (ruleManagementClose) {
        ruleManagementClose.addEventListener('click', hideRuleManagementModal);
    }
    
    // 取消按钮事件
    if (cancelRuleManagement) {
        cancelRuleManagement.addEventListener('click', hideRuleManagementModal);
    }
    
    // 提交按钮事件
    if (submitRuleManagement) {
        submitRuleManagement.addEventListener('click', submitRuleForm);
    }
    
    // 点击模态框外部关闭
    modal.addEventListener('click', function(e) {
        if (e.target === modal) {
            hideRuleManagementModal();
        }
    });
}

// 打开规则模态框
function openRuleModal(type, ruleId = null) {
    const modal = document.getElementById('ruleManagementModal');
    const modalTitle = document.getElementById('ruleModalTitle');
    const ruleForm = document.getElementById('ruleManagementForm');
    
    if (!modal || !modalTitle || !ruleForm) return;
    
    // 重置表单
    ruleForm.reset();
    document.getElementById('ruleId').value = '';
    
    if (type === 'add') {
        modalTitle.textContent = '新增规则';
    } else if (type === 'edit') {
        modalTitle.textContent = '编辑规则';
        // 加载规则数据
        loadRuleData(ruleId);
    }
    
    // 显示模态框 - 使用CSS类控制显示效果
    modal.classList.add('show');
    
    // 确保模态框内容显示
    const content = modal.querySelector('.modal-content');
    if (content) {
        content.classList.add('show');
    }
}

// 加载规则数据
function loadRuleData(ruleId) {
    fetch(`/api/rule_management/${ruleId}`)
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                const rule = data.rule;
                document.getElementById('ruleId').value = rule.id;
                document.getElementById('newRuleName').value = rule.name;
                document.getElementById('newRuleUrl').value = rule.url;
                document.getElementById('newRuleTitleXpath').value = rule.title_xpath || '';
                document.getElementById('newRuleContentXpath').value = rule.content_xpath || '';
                document.getElementById('newRuleDescription').value = rule.description || '';
                document.getElementById('newRuleCategory').value = rule.category || '';
            } else {
                alert('加载规则数据失败: ' + data.error);
                hideRuleManagementModal();
            }
        })
        .catch(error => {
            alert('加载规则数据失败: ' + error.message);
            hideRuleManagementModal();
        });
}

// 隐藏规则管理模态框
function hideRuleManagementModal() {
    const modal = document.getElementById('ruleManagementModal');
    if (!modal) return;
    
    const modalContent = modal.querySelector('.modal-content');
    if (modalContent) {
        modalContent.classList.remove('show');
    }
    // 延迟移除show类，以便动画效果完成
    setTimeout(() => {
        modal.classList.remove('show');
    }, 300);
}

// 提交规则表单
function submitRuleForm() {
    const ruleId = document.getElementById('ruleId').value;
    const name = document.getElementById('newRuleName').value.trim();
    const url = document.getElementById('newRuleUrl').value.trim();
    const titleXpath = document.getElementById('newRuleTitleXpath').value.trim();
    const contentXpath = document.getElementById('newRuleContentXpath').value.trim();
    const description = document.getElementById('newRuleDescription').value.trim();
    const category = document.getElementById('newRuleCategory').value.trim();
    
    // 表单验证
    if (!name || !url) {
        alert('规则名称和URL不能为空');
        return;
    }
    
    const ruleData = {
        name: name,
        url: url,
        title_xpath: titleXpath,
        content_xpath: contentXpath,
        description: description,
        category: category
    };
    
    const method = ruleId ? 'PUT' : 'POST';
    const urlPath = ruleId ? `/api/rule_management/${ruleId}` : '/api/rule_management';
    
    fetch(urlPath, {
        method: method,
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(ruleData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert(ruleId ? '规则更新成功' : '规则创建成功');
            hideRuleManagementModal();
            loadRuleList();
        } else {
            alert((ruleId ? '规则更新失败' : '规则创建失败') + ': ' + data.error);
        }
    })
    .catch(error => {
        alert((ruleId ? '规则更新失败' : '规则创建失败') + ': ' + error.message);
    });
}

// 编辑规则
function editRule(ruleId) {
    openRuleModal('edit', ruleId);
}

// 删除规则
function deleteRule(ruleId) {
    if (confirm('确定要删除这条规则吗？')) {
        fetch(`/api/rule_management/${ruleId}`, {
            method: 'DELETE'
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                alert('规则删除成功');
                loadRuleList();
            } else {
                alert('规则删除失败: ' + data.error);
            }
        })
        .catch(error => {
            alert('规则删除失败: ' + error.message);
        });
    }
}

// 复制规则
function copyRule(ruleId) {
    fetch(`/api/rule_management/${ruleId}/copy`, {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert('规则复制成功');
            loadRuleList();
        } else {
            alert('规则复制失败: ' + data.error);
        }
    })
    .catch(error => {
        alert('规则复制失败: ' + error.message);
    });
}

// 初始化深采内容管理功能
function initDetailsManagement() {
    // 检查是否在仪表盘页面
    if (document.querySelector('.dashboard-container')) {
        // 加载深采内容列表
        loadDetailsList();
    }
}

// 加载深采内容列表
function loadDetailsList() {
    const detailsList = document.getElementById('detailsList');
    if (!detailsList) return;
    
    // 显示加载状态
    detailsList.innerHTML = '<div class="loading">正在加载深采内容...</div>';
    
    // 调用API获取深采内容列表
    fetch('/api/details_management')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                displayDetailsList(data.data);
            } else {
                detailsList.innerHTML = '<div class="error-message">加载深采内容失败: ' + data.error + '</div>';
            }
        })
        .catch(error => {
            detailsList.innerHTML = '<div class="error-message">加载深采内容失败: ' + error.message + '</div>';
        });
}

// 显示深采内容列表
function displayDetailsList(details) {
    const detailsList = document.getElementById('detailsList');
    if (!detailsList) return;
    
    if (details.length === 0) {
        detailsList.innerHTML = '<div class="no-data"><i class="fas fa-file-alt"></i><p>暂无深采内容</p></div>';
        return;
    }
    
    let html = '<table class="details-table"><thead><tr><th>标题</th><th>URL</th><th>域名</th><th>采集时间</th><th>状态</th><th>操作</th></tr></thead><tbody>';
    
    details.forEach(item => {
        html += `
            <tr>
                <td class="title-cell">${escapeHtml(item.title)}</td>
                <td class="url-cell">${escapeHtml(item.url)}</td>
                <td>${escapeHtml(item.domain)}</td>
                <td>${new Date(item.crawled_at).toLocaleString()}</td>
                <td><span class="status-badge ${item.status}">${item.status}</span></td>
                <td class="action-buttons">
                    <button class="btn btn-sm btn-primary" onclick="viewDetails(${item.id})" title="查看详情">
                        <i class="fas fa-eye"></i>
                    </button>
                    <button class="btn btn-sm btn-warning" onclick="editDetails(${item.id})" title="编辑">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn btn-sm btn-danger" onclick="deleteDetails(${item.id})" title="删除">
                        <i class="fas fa-trash"></i>
                    </button>
                </td>
            </tr>
        `;
    });
    
    html += '</tbody></table>';
    detailsList.innerHTML = html;
}

// 查看深采内容详情
function viewDetails(id) {
    fetch(`/api/details_management/${id}`)
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                const item = data.data;
                // 创建详情弹窗
                const modal = document.createElement('div');
                modal.className = 'modal show';
                modal.innerHTML = `
                    <div class="modal-content show">
                        <div class="modal-header">
                            <h3>深采内容详情</h3>
                            <button class="modal-close" onclick="this.closest('.modal').remove()">
                                <i class="fas fa-times"></i>
                            </button>
                        </div>
                        <div class="modal-body">
                            <div class="detail-item">
                                <label>标题:</label>
                                <div>${escapeHtml(item.title)}</div>
                            </div>
                            <div class="detail-item">
                                <label>URL:</label>
                                <div><a href="${escapeHtml(item.url)}" target="_blank">${escapeHtml(item.url)}</a></div>
                            </div>
                            <div class="detail-item">
                                <label>域名:</label>
                                <div>${escapeHtml(item.domain)}</div>
                            </div>
                            <div class="detail-item">
                                <label>采集时间:</label>
                                <div>${new Date(item.crawled_at).toLocaleString()}</div>
                            </div>
                            <div class="detail-item">
                                <label>状态:</label>
                                <div><span class="status-badge ${item.status}">${item.status}</span></div>
                            </div>
                            <div class="detail-item detail-content">
                                <label>内容:</label>
                                <div>${escapeHtml(item.content).replace(/\n/g, '<br>')}</div>
                            </div>
                        </div>
                        <div class="modal-footer">
                            <button class="btn btn-secondary" onclick="this.closest('.modal').remove()">关闭</button>
                        </div>
                    </div>
                `;
                document.body.appendChild(modal);
            } else {
                alert('获取详情失败: ' + data.error);
            }
        })
        .catch(error => {
            alert('获取详情失败: ' + error.message);
        });
}

// 编辑深采内容
function editDetails(id) {
    fetch(`/api/details_management/${id}`)
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                const item = data.data;
                // 创建编辑弹窗
                const modal = document.createElement('div');
                modal.className = 'modal show';
                modal.innerHTML = `
                    <div class="modal-content show">
                        <div class="modal-header">
                            <h3>编辑深采内容</h3>
                            <button class="modal-close" onclick="this.closest('.modal').remove()">
                                <i class="fas fa-times"></i>
                            </button>
                        </div>
                        <div class="modal-body">
                            <form id="editDetailsForm">
                                <input type="hidden" id="editDetailsId" value="${item.id}">
                                <div class="form-group">
                                    <label for="editDetailsTitle">标题:</label>
                                    <input type="text" id="editDetailsTitle" value="${escapeHtml(item.title)}" class="form-control">
                                </div>
                                <div class="form-group">
                                    <label for="editDetailsContent">内容:</label>
                                    <textarea id="editDetailsContent" rows="10" class="form-control">${escapeHtml(item.content)}</textarea>
                                </div>
                                <div class="form-group">
                                    <label for="editDetailsStatus">状态:</label>
                                    <select id="editDetailsStatus" class="form-control">
                                        <option value="success" ${item.status === 'success' ? 'selected' : ''}>成功</option>
                                        <option value="failed" ${item.status === 'failed' ? 'selected' : ''}>失败</option>
                                    </select>
                                </div>
                            </form>
                        </div>
                        <div class="modal-footer">
                            <button class="btn btn-secondary" onclick="this.closest('.modal').remove()">取消</button>
                            <button class="btn btn-primary" onclick="submitEditDetails()">保存</button>
                        </div>
                    </div>
                `;
                document.body.appendChild(modal);
            } else {
                alert('获取详情失败: ' + data.error);
            }
        })
        .catch(error => {
            alert('获取详情失败: ' + error.message);
        });
}

// 提交编辑表单
function submitEditDetails() {
    const id = document.getElementById('editDetailsId').value;
    const title = document.getElementById('editDetailsTitle').value.trim();
    const content = document.getElementById('editDetailsContent').value.trim();
    const status = document.getElementById('editDetailsStatus').value;
    
    // 表单验证
    if (!title || !content) {
        alert('标题和内容不能为空');
        return;
    }
    
    // 提交表单
    fetch(`/api/details_management/${id}`, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ title, content, status })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert('内容更新成功');
            // 关闭弹窗
            document.querySelector('.modal').remove();
            // 重新加载列表
            loadDetailsList();
        } else {
            alert('更新失败: ' + data.error);
        }
    })
    .catch(error => {
        alert('更新失败: ' + error.message);
    });
}

// 删除深采内容
function deleteDetails(id) {
    if (confirm('确定要删除这条深采内容吗？')) {
        fetch(`/api/details_management/${id}`, {
            method: 'DELETE'
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                alert('内容删除成功');
                // 重新加载列表
                loadDetailsList();
            } else {
                alert('删除失败: ' + data.error);
            }
        })
        .catch(error => {
            alert('删除失败: ' + error.message);
        });
    }
}

// 更新批量删除按钮状态
function updateBatchDeleteButton() {
    const checkboxes = document.querySelectorAll('.rule-checkbox:checked');
    const batchDeleteBtn = document.getElementById('batchDeleteBtn');
    if (batchDeleteBtn) {
        batchDeleteBtn.disabled = checkboxes.length === 0;
    }
}

// 批量删除规则
function batchDeleteRules() {
    const checkboxes = document.querySelectorAll('.rule-checkbox:checked');
    const ruleIds = Array.from(checkboxes).map(checkbox => parseInt(checkbox.dataset.id));
    
    if (ruleIds.length === 0) {
        alert('请选择要删除的规则');
        return;
    }
    
    if (confirm(`确定要删除选中的 ${ruleIds.length} 条规则吗？`)) {
        fetch('/api/rule_management/batch_delete', {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ rule_ids: ruleIds })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                alert('规则删除成功');
                loadRuleList();
            } else {
                alert('规则删除失败: ' + data.error);
            }
        })
        .catch(error => {
            alert('规则删除失败: ' + error.message);
        });
    }
}

// HTML转义函数
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}