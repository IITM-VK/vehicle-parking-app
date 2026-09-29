<template>
    <div class="auth-container">
        <Header />
        <main class="auth-main container py-5 d-flex flex-column flex-md-row align-items-center justify-content-between">
        <div class="info-section text-center text-md-start mb-4 mb-md-0 w-100 w-md-50 pe-md-5">
            <h2 class="fw-bold">Create your Parkary account</h2>
            <p class="text-muted">Book parking, reserve spots, and manage everything with ease.</p>
        </div>
        <div class="auth-box shadow p-4 rounded w-100 w-md-50 bg-white">
            <h4 class="mb-3 fw-semibold">Sign Up</h4>

            <div v-if="error" class="alert alert-danger alert-dismissible fade show" role="alert">
            {{ error }}
            <button type="button" class="btn-close" @click="error = ''"></button>
            </div>

            <form @submit.prevent="register">
            <div class="mb-3">
                <label class="form-label">Email</label>
                <input v-model="email" type="email" class="form-control" required />
            </div>
            <div class="mb-3">
                <label class="form-label">Username</label>
                <input v-model="username" type="text" class="form-control" required />
            </div>
            <div class="mb-3">
                <label class="form-label">Password</label>
                <input v-model="password" type="password" class="form-control" required />
            </div>
            <div class="mb-4">
                <label class="form-label">Confirm Password</label>
                <input v-model="confirmPassword" type="password" class="form-control" required />
            </div>
            <button type="submit" class="btn btn-success w-100">Register</button>
            </form>

            <router-link to="/login" class="text-decoration-none d-block mt-3 text-center">
            Already have an account? <strong>Sign In</strong>
            </router-link>
        </div>
        </main>
        <Footer />
    </div>
</template>

<script>
import Header from '@/components/Header.vue'
import Footer from '@/components/Footer.vue'
import { registerUser } from '@/services/api'
import { toast } from 'vue3-toastify'
export default {
    components: { Header, Footer },
    data() {
        return { email: '', username: '', password: '', confirmPassword: '' }
    },
    methods: {
        async register() {
        try {
            await registerUser({
            email: this.email,
            username: this.username,
            password: this.password,
            confirm_password: this.confirmPassword
            })
            toast.success('Registered! Please log in.')
            this.$router.push('/login')
        } catch (err) {
            toast.error(err.response?.data?.message || 'Registration failed.')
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