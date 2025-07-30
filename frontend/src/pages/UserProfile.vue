<!-- src/pages/UserProfile.vue -->
<template>
    <div class="dashboard">
        <Navbar />
        <div class="container py-4">
        <h3 class="text-primary mb-4">👤 My Profile</h3>

        <!-- Profile Image + Upload -->
        <div class="mb-4 d-flex align-items-center gap-3">
            <img :src="getProfileImageUrl(profile.profile_image_url)" class="rounded-circle border" style="width: 100px; height: 100px; object-fit: cover" />
            <div>
            <input type="file" @change="handleImageUpload" accept="image/*" />
            <button v-if="profile.profile_image_url" class="btn btn-sm btn-danger mt-2" @click="deleteImage">Remove</button>
            </div>
        </div>

        <!-- Profile Form -->
        <form @submit.prevent="updateProfile" class="row g-3">
            <div class="col-md-6">
            <label>Email</label>
            <input v-model="profile.email" type="email" class="form-control" />
            </div>
            <div class="col-md-6">
            <label>Username</label>
            <input v-model="profile.username" type="text" class="form-control" />
            </div>
            <div class="col-md-6">
            <label>Full Name</label>
            <input v-model="profile.full_name" type="text" class="form-control" />
            </div>
            <div class="col-md-6">
            <label>Phone Number</label>
            <input v-model="profile.phone_number" type="text" class="form-control" />
            </div>
            <div class="col-md-6">
            <label>Gender</label>
            <select v-model="profile.gender" class="form-select">
                <option value="">Select</option>
                <option value="male">Male</option>
                <option value="female">Female</option>
                <option value="other">Other</option>
            </select>
            </div>
            <div class="col-md-6">
            <label>Age</label>
            <input v-model="profile.age" type="number" class="form-control" />
            </div>
            <div class="col-md-6">
            <label>Address</label>
            <input v-model="profile.address" type="text" class="form-control" />
            </div>
            <div class="col-md-6">
            <label>City</label>
            <input v-model="profile.city" type="text" class="form-control" />
            </div>
            <div class="col-md-6">
            <label>State</label>
            <input v-model="profile.state" type="text" class="form-control" />
            </div>
            <div class="col-md-6">
            <label>Country</label>
            <input v-model="profile.country" type="text" class="form-control" />
            </div>
            <div class="col-md-6">
            <label>Postal Code</label>
            <input v-model="profile.postal_code" type="text" class="form-control" />
            </div>

            <div class="col-12">
            <button class="btn btn-primary w-100">Save Changes</button>
            </div>
        </form>

        <!-- Change Password -->
        <div class="mt-5">
            <h5>🔐 Change Password</h5>
            <form @submit.prevent="changePassword" class="row g-3">
            <div class="col-md-4">
                <input v-model="passwords.old_password" type="password" class="form-control" placeholder="Old Password" />
            </div>
            <div class="col-md-4">
                <input v-model="passwords.new_password" type="password" class="form-control" placeholder="New Password" />
            </div>
            <div class="col-md-4">
                <input v-model="passwords.confirm_password" type="password" class="form-control" placeholder="Confirm Password" />
            </div>
            <div class="col-12">
                <button class="btn btn-outline-primary">Update Password</button>
            </div>
            </form>
        </div>

        <!-- Deactivate -->
        <div class="mt-4 text-end">
            <button class="btn btn-sm btn-danger" @click="deactivateAccount">Deactivate My Account</button>
        </div>
        </div>
        <Footer />
    </div>
</template>

<script>
import Navbar from '@/components/Navbar.vue'
import Footer from '@/components/Footer.vue'
import { useAuthStore } from '@/store/auth'
import {
    getUserProfile,
    updateUserProfile,
    updateProfilePicture,
    deleteProfilePicture,
    changeUserPassword,
    deactivateAccount
} from '@/services/api'
import { toast } from 'vue3-toastify'
import 'vue3-toastify/dist/index.css'

export default {
    components: { Navbar, Footer },
    data() {
        return {
        profile: {},
        passwords: { old_password: '', new_password: '', confirm_password: '' },
        defaultImage: require('@/assets/default_pic.jpg') // Vue's way to load static asset
        }
    },
    methods: {
        async loadProfile() {
        const res = await getUserProfile()
        if (res.success) {
            this.profile = {
            ...res.profile,
            email: res.profile.email,
            username: res.profile.username
            }
        }
        },
        getProfileImageUrl(path) {
        if (!path) return this.defaultImage
        return path.startsWith('http') ? path : `http://localhost:5000${path}`
        },
        async updateProfile() {
        const res = await updateUserProfile(this.profile)
        toast[res.success ? 'success' : 'error'](res.message)
        },
        async handleImageUpload(e) {
        const file = e.target.files[0]
        if (!file) return

        const formData = new FormData()
        formData.append('image', file)

        const res = await updateProfilePicture(formData)
        if (res.success) {
            this.profile.profile_image_url = res.url
            const auth = useAuthStore()
            auth.updateProfileImage(res.url)
            toast.success(res.message)
        } else toast.error(res.message)
        },
        async deleteImage() {
        const res = await deleteProfilePicture()
        if (res.success) {
            this.profile.profile_image_url = null
            const auth = useAuthStore()
            auth.updateProfileImage(null)
            toast.success(res.message)
        }
        },
        async changePassword() {
        const res = await changeUserPassword(this.passwords)
        toast[res.success ? 'success' : 'error'](res.message)
        this.passwords = { old_password: '', new_password: '', confirm_password: '' }
        },
        async deactivateAccount() {
        if (confirm('Are you sure you want to deactivate your account?')) {
            const res = await deactivateAccount()
            toast[res.success ? 'success' : 'error'](res.message)
            if (res.success) {
            localStorage.clear()
            this.$router.push('/login')
            }
        }
        }
    },
    mounted() {
        this.loadProfile()
    }
}
</script>

<style scoped>
input,
select {
    font-size: 14px;
}
</style>
