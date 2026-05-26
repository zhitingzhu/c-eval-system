import api from './request'

export const login = (data) => api.post('/api/user/login', data)
export const logout = (token) => api.post('/api/user/logout', null, { params: { token } })
export const getMe = () => api.get('/api/user/me')

export const getCourses = (token) => api.get('/api/course/list', { params: { token } })
export const createCourse = (data) => api.post('/api/course/create', null, { params: data })

export const getLessons = (token, course_id) => api.get('/api/lesson/list', { params: { token, course_id } })
export const getLessonDetail = (token, lesson_id) => api.get('/api/lesson/detail', { params: { token, lesson_id } })
export const saveLesson = (data) => api.post('/api/lesson/save', null, { params: data })
export const deleteLesson = (token, lesson_id) => api.post('/api/lesson/delete', null, { params: { token, lesson_id } })
export const getSubmitToken = (token, lesson_id) => api.get('/api/lesson/submit_token', { params: { token, lesson_id } })

export const getSubmitInfo = (lesson_id) => api.get('/api/submit/info2', { params: { lesson_id } })
export const submitCode = (data) => api.post('/api/submit/code', data)
export const getSubmits = (lesson_id) => api.get('/api/submit/list', { params: { lesson_id } })

export const triggerEvaluate = (token, lesson_id) => api.post('/api/report/evaluate', null, { params: { token, lesson_id } })
export const getDashboard = (token, lesson_id) => api.get('/api/report/dashboard', { params: { token, lesson_id } })
export const getDetail = (token, lesson_id) => api.get('/api/report/detail', { params: { token, lesson_id } })
export const exportPdf = (lesson_id) => `http://localhost:8765/api/report/export?lesson_id=${lesson_id}&token=${localStorage.getItem('token')}`
