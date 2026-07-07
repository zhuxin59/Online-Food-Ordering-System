import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000
})

// 请求拦截器
api.interceptors.request.use(config => {
  const user = JSON.parse(localStorage.getItem('canteen_user') || '{}')
  if (user.student_id) {
    config.params = { ...config.params, student_id: user.student_id }
  }
  return config
})

// 响应拦截器
api.interceptors.response.use(
  response => response.data,
  error => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

export default {
  // 认证
  login: (data) => api.post('/auth/login', data),
  register: (data) => api.post('/auth/register', data),

  // 学生信息
  getProfile: (studentId) => api.get('/student/profile', { params: { student_id: studentId } }),
  updateProfile: (data) => api.put('/student/profile', data),
  getOrderHistory: (studentId) => api.get('/student/history', { params: { student_id: studentId } }),

  // 餐种
  getMeals: (group) => api.get('/meals', { params: { group } }),
  getMealGroups: () => api.get('/meals/groups'),
  addMeal: (data) => api.post('/meals', data),
  updateMeal: (id, data) => api.put(`/meals/${id}`, data),
  deleteMeal: (id) => api.delete(`/meals/${id}`),
  getMealRatings: (mealId) => api.get(`/meals/${mealId}/ratings`),

  // 订单
  createOrder: (data) => api.post('/orders', data),

  // 评价
  addRating: (data) => api.post('/ratings', data),
  getAllRatings: () => api.get('/admin/ratings'),

  // 充值
  applyRecharge: (data) => api.post('/student/recharge', data),
  getRechargeHistory: (studentId) => api.get('/student/recharges', { params: { student_id: studentId } }),

  // 管理员 - 学生管理
  getStudents: () => api.get('/admin/students'),
  approveStudent: (id) => api.post(`/admin/students/${id}/approve`),
  rejectStudent: (id) => api.post(`/admin/students/${id}/reject`),
  deleteStudent: (id) => api.delete(`/admin/students/${id}`),
  rechargeBalance: (data) => api.post('/admin/balance', data),
  getRechargeApplications: () => api.get('/admin/recharges'),
  approveRecharge: (id) => api.post(`/admin/recharges/${id}/approve`),
  rejectRecharge: (id) => api.post(`/admin/recharges/${id}/reject`),
  deleteRecharge: (id) => api.delete(`/admin/recharges/${id}`),

  // 统计
  getDailyStats: (date) => api.get('/stats/daily', { params: { date } }),
  getMonthlyStats: (year, month) => api.get('/stats/monthly', { params: { year, month } }),
  getMealStats: () => api.get('/stats/meal'),

  // 上传
  uploadImage: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return axios.post('/api/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    }).then(res => res.data)
  }
}
