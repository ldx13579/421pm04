const API_BASE = '';

const api = {
    async request(endpoint, options = {}) {
        const url = API_BASE + endpoint;
        const config = {
            credentials: 'include',
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        };
        
        if (config.body && typeof config.body !== 'string') {
            config.body = JSON.stringify(config.body);
        }
        
        try {
            const response = await fetch(url, config);
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.message || '请求失败');
            }
            
            return data;
        } catch (error) {
            throw error;
        }
    },
    
    auth: {
        async register(data) {
            return api.request('/api/auth/register', {
                method: 'POST',
                body: data
            });
        },
        
        async login(data) {
            return api.request('/api/auth/login', {
                method: 'POST',
                body: data
            });
        },
        
        async adminLogin(data) {
            return api.request('/api/auth/admin/login', {
                method: 'POST',
                body: data
            });
        },
        
        async logout() {
            return api.request('/api/auth/logout', {
                method: 'POST'
            });
        },
        
        async getCurrentUser() {
            return api.request('/api/auth/me');
        },
        
        async updateProfile(data) {
            return api.request('/api/auth/profile', {
                method: 'PUT',
                body: data
            });
        },
        
        async changePassword(data) {
            return api.request('/api/auth/password', {
                method: 'PUT',
                body: data
            });
        }
    },
    
    posts: {
        async getList(params = {}) {
            const queryString = new URLSearchParams(params).toString();
            return api.request(`/api/posts?${queryString}`);
        },
        
        async getById(id) {
            return api.request(`/api/posts/${id}`);
        },
        
        async create(data) {
            return api.request('/api/posts', {
                method: 'POST',
                body: data
            });
        },
        
        async update(id, data) {
            return api.request(`/api/posts/${id}`, {
                method: 'PUT',
                body: data
            });
        },
        
        async delete(id) {
            return api.request(`/api/posts/${id}`, {
                method: 'DELETE'
            });
        },
        
        async toggleLike(id) {
            return api.request(`/api/posts/${id}/like`, {
                method: 'POST'
            });
        },
        
        async getComments(id) {
            return api.request(`/api/posts/${id}/comments`);
        },
        
        async getMyPosts(params = {}) {
            const queryString = new URLSearchParams(params).toString();
            return api.request(`/api/posts/my?${queryString}`);
        }
    },
    
    comments: {
        async create(data) {
            return api.request('/api/comments', {
                method: 'POST',
                body: data
            });
        },
        
        async delete(id) {
            return api.request(`/api/comments/${id}`, {
                method: 'DELETE'
            });
        },
        
        async getMyComments(params = {}) {
            const queryString = new URLSearchParams(params).toString();
            return api.request(`/api/comments/my?${queryString}`);
        }
    },
    
    user: {
        async createReport(data) {
            return api.request('/api/user/reports', {
                method: 'POST',
                body: data
            });
        },
        
        async getMyReports(params = {}) {
            const queryString = new URLSearchParams(params).toString();
            return api.request(`/api/user/reports/my?${queryString}`);
        },
        
        async getHotPosts(limit = 10) {
            return api.request(`/api/user/posts/hot?limit=${limit}`);
        },
        
        async getNotifications(params = {}) {
            const queryString = new URLSearchParams(params).toString();
            return api.request(`/api/user/notifications?${queryString}`);
        },
        
        async getUnreadCount() {
            return api.request('/api/user/notifications/unread/count');
        },
        
        async markAsRead(id) {
            return api.request(`/api/user/notifications/${id}/read`, {
                method: 'POST'
            });
        },
        
        async markAllAsRead() {
            return api.request('/api/user/notifications/read-all', {
                method: 'POST'
            });
        },
        
        async deleteNotification(id) {
            return api.request(`/api/user/notifications/${id}`, {
                method: 'DELETE'
            });
        }
    },
    
    admin: {
        async getDashboard() {
            return api.request('/api/admin/dashboard');
        },
        
        async getUsers(params = {}) {
            const queryString = new URLSearchParams(params).toString();
            return api.request(`/api/admin/users?${queryString}`);
        },
        
        async banUser(id, data) {
            return api.request(`/api/admin/users/${id}/ban`, {
                method: 'POST',
                body: data
            });
        },
        
        async unbanUser(id) {
            return api.request(`/api/admin/users/${id}/unban`, {
                method: 'POST'
            });
        },
        
        async getAdmins(params = {}) {
            const queryString = new URLSearchParams(params).toString();
            return api.request(`/api/admin/admins?${queryString}`);
        },
        
        async createAdmin(data) {
            return api.request('/api/admin/admins', {
                method: 'POST',
                body: data
            });
        },
        
        async updateAdmin(id, data) {
            return api.request(`/api/admin/admins/${id}`, {
                method: 'PUT',
                body: data
            });
        },
        
        async deleteAdmin(id) {
            return api.request(`/api/admin/admins/${id}`, {
                method: 'DELETE'
            });
        },
        
        async banAdmin(id, data) {
            return api.request(`/api/admin/admins/${id}/ban`, {
                method: 'POST',
                body: data
            });
        },
        
        async unbanAdmin(id) {
            return api.request(`/api/admin/admins/${id}/unban`, {
                method: 'POST'
            });
        },
        
        async getPosts(params = {}) {
            const queryString = new URLSearchParams(params).toString();
            return api.request(`/api/admin/posts?${queryString}`);
        },
        
        async approvePost(id) {
            return api.request(`/api/admin/posts/${id}/approve`, {
                method: 'POST'
            });
        },
        
        async rejectPost(id) {
            return api.request(`/api/admin/posts/${id}/reject`, {
                method: 'POST'
            });
        },
        
        async deletePost(id) {
            return api.request(`/api/admin/posts/${id}`, {
                method: 'DELETE'
            });
        },
        
        async getComments(params = {}) {
            const queryString = new URLSearchParams(params).toString();
            return api.request(`/api/admin/comments?${queryString}`);
        },
        
        async approveComment(id) {
            return api.request(`/api/admin/comments/${id}/approve`, {
                method: 'POST'
            });
        },
        
        async rejectComment(id) {
            return api.request(`/api/admin/comments/${id}/reject`, {
                method: 'POST'
            });
        },
        
        async deleteComment(id) {
            return api.request(`/api/admin/comments/${id}`, {
                method: 'DELETE'
            });
        },
        
        async getReports(params = {}) {
            const queryString = new URLSearchParams(params).toString();
            return api.request(`/api/admin/reports?${queryString}`);
        },
        
        async resolveReport(id) {
            return api.request(`/api/admin/reports/${id}/resolve`, {
                method: 'POST'
            });
        },
        
        async getAnnouncements() {
            return api.request('/api/admin/announcements');
        },
        
        async createAnnouncement(data) {
            return api.request('/api/admin/announcements', {
                method: 'POST',
                body: data
            });
        },
        
        async updateAnnouncement(id, data) {
            return api.request(`/api/admin/announcements/${id}`, {
                method: 'PUT',
                body: data
            });
        },
        
        async deleteAnnouncement(id) {
            return api.request(`/api/admin/announcements/${id}`, {
                method: 'DELETE'
            });
        }
    }
};

function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

function formatDate(dateStr) {
    const date = new Date(dateStr);
    const now = new Date();
    const diff = now - date;
    
    if (diff < 60000) {
        return '刚刚';
    }
    if (diff < 3600000) {
        return Math.floor(diff / 60000) + '分钟前';
    }
    if (diff < 86400000) {
        return Math.floor(diff / 3600000) + '小时前';
    }
    if (diff < 604800000) {
        return Math.floor(diff / 86400000) + '天前';
    }
    
    return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function getPostTypeLabel(type) {
    const labels = {
        'confession': '表白',
        'wish': '祝福',
        'tucao': '吐槽'
    };
    return labels[type] || type;
}

function getPostTypeClass(type) {
    const classes = {
        'confession': 'post-type-confession',
        'wish': 'post-type-wish',
        'tucao': 'post-type-tucao'
    };
    return classes[type] || '';
}

function getStatusLabel(status) {
    const labels = {
        'pending': '待审核',
        'approved': '已通过',
        'rejected': '已拒绝'
    };
    return labels[status] || status;
}

function getStatusClass(status) {
    const classes = {
        'pending': 'status-pending',
        'approved': 'status-approved',
        'rejected': 'status-rejected'
    };
    return classes[status] || '';
}

function getAvatarInitial(name) {
    return name ? name.charAt(0).toUpperCase() : '?';
}

async function checkAuth() {
    try {
        const response = await api.auth.getCurrentUser();
        return response;
    } catch (error) {
        return null;
    }
}

function redirectTo(url) {
    window.location.href = url;
}

function getQueryParam(name) {
    const urlParams = new URLSearchParams(window.location.search);
    return urlParams.get(name);
}
