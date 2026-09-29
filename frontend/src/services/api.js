import axios from 'axios'
import { toast } from 'vue3-toastify'

// Single axios instance — proxied by vue.config.js to http://localhost:5000
const client = axios.create({
    baseURL: '/api',
    timeout: 15000,
})

// Attach token to every request
client.interceptors.request.use(config => {
    const token = localStorage.getItem('authToken')
    if (token) config.headers['Authentication-Token'] = token
    return config
})

// Handle errors globally
client.interceptors.response.use(
    res => res,
    async error => {
        if (!error.response) {
            toast.error('Network error — is the backend running?')
            return Promise.reject(error)
        }
        const status = error.response.status
        if (status === 401 || status === 403) {
            const { useAuthStore } = await import('@/store/auth')
            useAuthStore().logout()
        }
        return Promise.reject(error)
    }
)

export default client

// ── Auth ──────────────────────────────────────────────────────
export const registerUser   = (data)  => client.post('/auth/register', data)
export const loginUser      = (data)  => client.post('/auth/login', data)
export const logoutUser     = ()      => client.post('/auth/logout')
export const forgotPassword = (data)  => client.post('/auth/forgot_password', data)
export const resetPassword  = (data)  => client.post('/auth/reset_password', data)

// ── User Profile ──────────────────────────────────────────────
export const getUserProfile      = ()     => client.get('/user/profile')
export const updateUserProfile   = (data) => client.put('/user/profile', data)
export const updateProfilePicture = (fd)  => client.post('/user/profile_picture', fd)
export const deleteProfilePicture = ()    => client.delete('/user/profile_picture')
export const changeUserPassword  = (data) => client.put('/user/change_password', data)
export const deactivateAccount   = ()     => client.post('/user/deactivate_account')

// ── Vehicles ──────────────────────────────────────────────────
export const getVehicles      = ()              => client.get('/user/vehicles')
export const getVehicleTypes  = ()              => client.get('/user/vehicle-types')
export const addVehicle       = (data)          => client.post('/user/vehicles', data)
export const updateVehicle    = (id, data)      => client.put(`/user/vehicles/${id}`, data)
export const deleteVehicle    = (id)            => client.delete(`/user/vehicles/${id}`)

// ── Lots ──────────────────────────────────────────────────────
export const getUserLots      = (params)        => client.get('/user/lots', { params })
export const getAllLots        = ()              => client.get('/admin/lots')
export const getLotById        = (id)            => client.get(`/admin/lots/${id}`)
export const createLot         = (data)          => client.post('/admin/lots', data)
export const updateLot         = (id, data)      => client.put(`/admin/lots/${id}`, data)
export const deleteLot         = (id)            => client.delete(`/admin/lots/${id}`)
export const getLotSpots       = (lotId)         => client.get(`/admin/lotspots/${lotId}`)
export const getSpotDetail     = (spotId)        => client.get(`/admin/spots/${spotId}`)

// ── Reservations ──────────────────────────────────────────────
export const getReservations   = (params)        => client.get('/user/reservations', { params })
export const createReservation = (data)          => client.post('/user/reservations', data)
export const reservationAction = (id, data)      => client.put(`/user/reservations/${id}`, data)
export const getAdminReservations = (params)     => client.get('/admin/reservations', { params })

// ── Dashboard / Analytics ─────────────────────────────────────
export const getUserDashboard  = ()              => client.get('/user/dashboard')
export const getAdminDashboard = ()              => client.get('/admin/dashboard')
export const getUserAnalytics  = (metric, interval) => client.get('/user/analytics', { params: { metric, interval } })
export const getAdminAnalytics = (metric, interval) => client.get('/admin/analytics', { params: { metric, interval } })

// ── Payments ──────────────────────────────────────────────────
export const getPayments       = (params)        => client.get('/user/payments', { params })

// ── Subscriptions ─────────────────────────────────────────────
export const getSubscriptions  = ()              => client.get('/user/subscriptions')
export const createSubscription= (data)          => client.post('/user/subscriptions', data)
export const cancelSubscription= (id)            => client.put(`/user/subscriptions/${id}`)

// ── Notifications ─────────────────────────────────────────────
export const getNotifications  = ()              => client.get('/user/notifications')

// ── Feedback ──────────────────────────────────────────────────
export const submitFeedback    = (data)          => client.post('/user/feedback')
export const getFeedbacks      = ()              => client.get('/user/feedback')

// ── Admin ─────────────────────────────────────────────────────
export const getAdminUsers     = (params)        => client.get('/admin/users', { params })
export const getUserDetail     = (id)            => client.get(`/admin/users/${id}`)
export const updateUserStatus  = (id, data)      => client.put(`/admin/users/${id}`, data)
export const getActivityLogs   = (params)        => client.get('/admin/activity', { params })

// ── Export ────────────────────────────────────────────────────
export const triggerExport     = ()              => client.post('/user/export')
export const getExportList     = ()              => client.get('/user/exports')
export const downloadExport    = (id)            => client.get(`/user/export/download/${id}`, { responseType: 'blob' })