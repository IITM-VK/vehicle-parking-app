// src/store/auth.js
import { defineStore } from 'pinia'


export const useAuthStore = defineStore('auth', {
    state: () => ({
        token: localStorage.getItem('authToken') || null,
        user: JSON.parse(localStorage.getItem('authUser') || 'null'),
    }),

    getters: {
        isAuthenticated: (state) => !!state.token,
        userRole: (state) => state.user?.roles?.[0] || null
    },

    actions: {
        setToken(token) {
        this.token = token
        localStorage.setItem('authToken', token)
        },

        clearToken() {
        this.token = null
        localStorage.removeItem('authToken')
        },

        setUser(user) {
        this.user = user
        localStorage.setItem('authUser', JSON.stringify(user))
        localStorage.setItem('userRole', user.roles?.[0] || '')
        },

        updateProfileImage(url) {
                    if (this.user) {
                        this.user.profile_image_url = url
                        localStorage.setItem('authUser', JSON.stringify(this.user)) // 🔁 keep localStorage in sync
                    }
        },

        logout() {
        this.clearToken()
        this.user = null
        localStorage.removeItem('authUser')
        localStorage.removeItem('userRole')
        window.location.href = '/login'
        },

        logoutDueToExpiry() {
        console.warn("Session expired. Logging out.")
        this.logout()
        }
    }
})
