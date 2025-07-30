import axios from 'axios'

const BASE_URL = 'http://localhost:5000/api'

export const authApi = axios.create({ baseURL: `${BASE_URL}/auth` })
export const api = axios.create({ baseURL: BASE_URL })
export const userApi = axios.create({ baseURL: `${BASE_URL}/user` })
export const adminApi = axios.create({ baseURL: `${BASE_URL}/admin` })

export const getUserAnalytics = async (metric, interval = "weekly") => {
    try {
        const res = await userApi.get(`/analytics`, {
            params: { metric, interval }
        })
        return res.data
    } catch (err) {
        console.error(`Error fetching ${metric} analytics:`, err)
        return { labels: [], values: [] } // fallback for chart to not crash
    }
}
// --- User Profile APIs ---
export const getUserProfile = async () => {
    try {
        const res = await userApi.get('/profile')
        return res.data
    } catch (err) {
        console.error('Error fetching profile:', err)
        return { success: false, profile: {} }
    }
}

    export const updateUserProfile = async (data) => {
    try {
        const res = await userApi.put('/profile', data)
        return res.data
    } catch (err) {
        console.error('Error updating profile:', err)
        return { success: false, message: 'Failed to update profile.' }
    }
}

export const updateProfilePicture = async (formData) => {
    try {
        const res = await userApi.post('/profile_picture', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
        })
        return res.data
    } catch (err) {
        console.error('Error uploading profile picture:', err)
        return { success: false, message: 'Upload failed.' }
    }
}

export const deleteProfilePicture = async () => {
    try {
        const res = await userApi.delete('/profile_picture')
        return res.data
    } catch (err) {
        console.error('Error deleting profile picture:', err)
        return { success: false, message: 'Delete failed.' }
    }
}

export const changeUserPassword = async (data) => {
    try {
        const res = await userApi.put('/change_password', data)
        return res.data
    } catch (err) {
        console.error('Error changing password:', err)
        return { success: false, message: 'Password update failed.' }
    }
    }

export const deactivateAccount = async () => {
    try {
        const res = await userApi.post('/deactivate_account')
        return res.data
    } catch (err) {
        console.error('Error deactivating account:', err)
        return { success: false, message: 'Deactivation failed.' }
    }
}

export const getVehicleTypes = () => userApi.get('/vehicle-types')

// --- Admin API Functions ---
export const getAdminDashboard = async () => {
    try {
        const res = await adminApi.get('/dashboard')
        return { success: true, data: res.data.data }
    } catch (err) {
        console.error('Error fetching admin dashboard:', err)
        return { success: false, data: {} }
    }
}

export const getAdminReservations = async (filters = {}) => {
    try {
        const res = await adminApi.get('/reservations', { params: filters })
        return { success: true, data: res.data.reservations }
    } catch (err) {
        console.error('Error fetching admin reservations:', err)
        return { success: false, reservations: [] }
    }
}

export const getAdminActivityLogs = async () => {
    try {
        const res = await adminApi.get('/activity')
        return { success: true, data: res.data.logs }
    } catch (err) {
        console.error('Error fetching activity logs:', err)
        return { success: false, logs: [] }
    }
}

// --- Lot Management APIs ---

// Get all lots
export const getAllLots = async () => {
    try {
        const res = await adminApi.get('/lots')
        return res.data
    } catch (err) {
        console.error("Error fetching lots:", err)
        return { success: false, lots: [] }
    }
}

// Get a single lot detail (including its spots)
export const getLotById = async (lotId) => {
    try {
        const res = await adminApi.get(`/lots/${lotId}`)
        return res.data
    } catch (err) {
        console.error("Error fetching lot detail:", err)
        return { success: false, lot: null }
    }
}

// Create a new lot
export const createLot = async (lotData) => {
    try {
        const res = await adminApi.post('/lots', lotData)
        return res.data
    } catch (err) {
        console.error("Error creating lot:", err)
        return { success: false, message: "Failed to create lot" }
    }
}

// Update lot
export const updateLot = async (lotId, data) => {
    try {
        const res = await adminApi.put(`/lots/${lotId}`, data)
        return res.data
    } catch (err) {
        console.error("Error updating lot:", err)
        return { success: false, message: "Update failed" }
    }
}

// Delete lot
export const deleteLot = async (lotId) => {
    try {
        const res = await adminApi.delete(`/lots/${lotId}`)
        return res.data
    } catch (err) {
        console.error("Error deleting lot:", err)
        return { success: false, message: "Delete failed" }
    }
}

// Get all spots of a lot
export const getLotSpots = async (lotId) => {
    try {
        const res = await adminApi.get(`/lotspots/${lotId}`)
        return res.data
    } catch (err) {
        console.error("Error fetching spots:", err)
        return { success: false, spots: [] }
    }
}

// Get single spot detail
export const getSpotDetail = async (spotId) => {
    try {
        const res = await adminApi.get(`/spots/${spotId}`)
        return res.data
    } catch (err) {
        console.error("Error fetching spot detail:", err)
        return { success: false, spot: null }
    }
}

export const getAdminSummary = () => adminApi.get('/dashboard');
export const getAdminAnalytics = (metric, interval) =>
    adminApi.get(`/analytics?metric=${metric}&interval=${interval}`)





// Request: attach token
const attachToken = (config) => {
        const token = localStorage.getItem('authToken')
        if (token) config.headers['Authentication-Token'] = token
        return config
}

// Response: handle token expiry
const handleError = (error) => {
    if (!error.response) {
        console.error('Network error: backend unreachable or CORS issue', error)
        alert('Network error: Backend may be offline or CORS not allowed.')
        return Promise.reject(error)
    }

    if ([401, 403].includes(error.response.status)) {
        // Lazy load Pinia store inside handler
        import('@/store/auth').then(({ useAuthStore }) => {
        const auth = useAuthStore()
        auth.logoutDueToExpiry()
        }).catch(() => {
        localStorage.clear()
        window.location.href = '/login'
        })
    }

    return Promise.reject(error)
}


// Apply interceptors
authApi.interceptors.request.use(attachToken)
userApi.interceptors.request.use(attachToken)
adminApi.interceptors.request.use(attachToken)
api.interceptors.request.use(attachToken)

authApi.interceptors.response.use(res => res, handleError)
userApi.interceptors.response.use(res => res, handleError)
adminApi.interceptors.response.use(res => res, handleError)
api.interceptors.response.use(res => res, handleError)
