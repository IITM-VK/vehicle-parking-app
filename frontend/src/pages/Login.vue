<template>
    <div class="auth-container">
        <Header />
        <main class="auth-main container py-5 d-flex flex-column flex-md-row align-items-center justify-content-between">
        <div class="info-section text-center text-md-start mb-4 mb-md-0 w-100 w-md-50 pe-md-5">
            <h2 class="fw-bold">Welcome back to Parkary</h2>
            <p class="text-muted">Log in and get access to your parking dashboard instantly.</p>
        </div>
        <div class="auth-box shadow p-4 rounded w-100 w-md-50 bg-white">
            <h4 class="mb-3 fw-semibold">Sign In</h4>

            <div v-if="error" class="alert alert-danger alert-dismissible fade show" role="alert">
            {{ error }}
            <button type="button" class="btn-close" @click="error = ''"></button>
            </div>

            <form @submit.prevent="login">
            <div class="mb-3">
                <label class="form-label">Email</label>
                <input v-model="email" type="email" class="form-control" required />
            </div>
            <div class="mb-4">
                <label class="form-label">Password</label>
                <input v-model="password" type="password" class="form-control" required />
            </div>
            <button type="submit" class="btn btn-primary w-100">Login</button>
            </form>

            <div class="d-flex justify-content-between mt-3">
            <router-link to="/register" class="text-decoration-none">
                New user? <strong>Sign Up</strong>
            </router-link>
            <router-link to="/forgot-password" class="text-decoration-none text-danger">
                Forgot Password?
            </router-link>
            </div>
        </div>
        </main>
        <Footer />
    </div>
</template>


<script>
import Header from '@/components/Header.vue'
import Footer from '@/components/Footer.vue'
import { useAuthStore } from '@/store/auth'
import { loginUser, getUserProfile } from '@/services/api'
import { toast } from 'vue3-toastify'

export default {
    components: { Header, Footer },
    data() {
        return {
        email: '',
        password: '',
        error: '',
        loading: false
        }
    },
    methods: {
        async login() {
        this.error = ''
        this.loading = true
        try {
            const { data } = await loginUser({
            email: this.email,
            password: this.password
            })

            const token = data.response['Authentication-Token']
            const roles = data.user.roles || []
            const role = roles[0] || ''

            const auth = useAuthStore()
            auth.setToken(token)

            let fullUser = { roles }

            if (role === 'user') {
            const profileRes = await getUserProfile()
            const pd = profileRes.data
            if (!pd.success) {
                this.error = 'Failed to fetch profile details.'
                this.loading = false
                return
            }
            fullUser = { ...pd.profile, roles }
            }

            auth.setUser(fullUser)

            // Redirect based on role
            if (role === 'admin') {
            this.$router.push('/admin/dashboard')
            } else {
            this.$router.push('/user/dashboard')
            }
        } catch (err) {
            this.error = err.response?.data?.message || 'Login failed.'
        } finally {
            this.loading = false
        }
        }
    }
}
</script>


<style scoped>
.auth-container {
    background: #f8f9fa;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
}
.auth-box input {
    border-radius: 0.5rem;
}
.auth-box {
    max-width: 450px;
}
</style>