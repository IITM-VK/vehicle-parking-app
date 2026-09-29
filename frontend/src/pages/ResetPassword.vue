<template>
    <div class="auth-container">
        <Header />
        <main class="auth-main container py-5 d-flex flex-column flex-md-row align-items-center justify-content-between">
        <div class="info-section text-center text-md-start mb-4 mb-md-0 w-100 w-md-50 pe-md-5">
            <h2 class="fw-bold">Reset your password</h2>
            <p class="text-muted">Enter the OTP sent to your email and set a new password.</p>
        </div>
        <div class="auth-box shadow p-4 rounded w-100 w-md-50 bg-white">
            <h4 class="mb-3 fw-semibold">Reset Password</h4>

            <div v-if="error" class="alert alert-danger alert-dismissible fade show" role="alert">
            {{ error }}
            <button type="button" class="btn-close" @click="error = ''"></button>
            </div>

            <form @submit.prevent="resetPassword">
            <div class="mb-3">
                <label class="form-label">Email</label>
                <input v-model="email" type="email" class="form-control" required />
            </div>
            <div class="mb-3">
                <label class="form-label">OTP</label>
                <input v-model="otp" type="text" class="form-control" required />
            </div>
            <div class="mb-3">
                <label class="form-label">New Password</label>
                <input v-model="newPassword" type="password" class="form-control" required />
            </div>
            <div class="mb-4">
                <label class="form-label">Confirm Password</label>
                <input v-model="confirmPassword" type="password" class="form-control" required />
            </div>
            <button type="submit" class="btn btn-success w-100">Reset Password</button>
            </form>

            <router-link to="/login" class="text-decoration-none d-block mt-3 text-center">
            Back to <strong>Login</strong>
            </router-link>
        </div>
        </main>
        <Footer />
    </div>
</template>


<script>
import Header from '@/components/Header.vue'
import Footer from '@/components/Footer.vue'
import { resetPassword } from '@/services/api'
import { toast } from 'vue3-toastify'

export default {
    components: { Header, Footer },
    data() {
        return {
        email: '',
        otp: '',
        newPassword: '',
        confirmPassword: ''
        }
    },
    methods: {
        async resetPassword() {
        try {
            await resetPassword({
            email: this.email,
            otp: this.otp,
            new_password: this.newPassword,
            confirm_password: this.confirmPassword
            })
            toast.success('Password reset successful')
            this.$router.push('/login')
        } catch (err) {
            toast.error(err.response?.data?.message || 'Failed to reset password')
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