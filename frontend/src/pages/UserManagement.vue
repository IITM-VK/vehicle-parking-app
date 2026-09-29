<template>
    <div class="d-flex">
        <AdminSidebar />

        <div class="flex-grow-1">
        <AdminHeader @logout="logout" />

        <div class="container flex-grow-1 px-4 pt-4" style="margin-left: 250px; margin-top: 64px;">
            <!-- Filters -->
            <div class="d-flex justify-content-between mb-3">
            <input v-model="filters.search" class="form-control me-2" placeholder="Search by email or username" />
            <select v-model="filters.active" class="form-select w-auto">
                <option value="">All</option>
                <option value="true">Active</option>
                <option value="false">Inactive</option>
            </select>
            <button class="btn btn-primary ms-2" @click="fetchUsers">Apply Filters</button>
            </div>

            <!-- User Table -->
            <table class="table table-bordered">
            <thead class="table-light">
                <tr>
                <th>ID</th>
                <th>Email</th>
                <th>Username</th>
                <th>Role</th>
                <th>Active</th>
                <th>Created At</th>
                <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="user in users" :key="user.id">
                <td>{{ user.id }}</td>
                <td>{{ user.email }}</td>
                <td>{{ user.username }}</td>
                <td>{{ user.roles.join(', ') }}</td>
                <td>
                    <span :class="['badge', user.active ? 'bg-success' : 'bg-secondary']">
                    {{ user.active ? 'Yes' : 'No' }}
                    </span>
                </td>
                <td>{{ formatDate(user.created_at) }}</td>
                <td>
                    <button class="btn btn-sm btn-info me-1" @click="viewUser(user.id)">View</button>
                    <button
                    class="btn btn-sm"
                    :class="user.active ? 'btn-danger' : 'btn-success'"
                    @click="toggleUserStatus(user.id, !user.active)"
                    >
                    {{ user.active ? 'Deactivate' : 'Activate' }}
                    </button>
                </td>
                </tr>
            </tbody>
            </table>
        </div>

        <!-- View User Modal -->
        <div class="modal fade" id="userModal" tabindex="-1">
            <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                <h5 class="modal-title">User Details</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body" v-if="userDetail">
                <p><strong>Name:</strong> {{ userDetail.profile?.full_name }}</p>
                <p><strong>Email:</strong> {{ userDetail.email }}</p>
                <p><strong>Username:</strong> {{ userDetail.username }}</p>
                <p><strong>Phone:</strong> {{ userDetail.profile?.phone_number }}</p>
                <p><strong>Gender:</strong> {{ userDetail.profile?.gender }}</p>
                <p><strong>City:</strong> {{ userDetail.profile?.city }}</p>
                <p><strong>Role:</strong> {{ userDetail.roles?.join(', ') }}</p>
                <p><strong>Status:</strong> {{ userDetail.active ? 'Active' : 'Inactive' }}</p>
                </div>
            </div>
            </div>
        </div>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getAdminUsers, getUserDetail, updateUserStatus } from '@/services/api'
import AdminSidebar from '@/components/AdminSidebar.vue'
import AdminHeader from '@/components/AdminHeader.vue'
import { useAuthStore } from '@/store/auth'
import { toast } from 'vue3-toastify'

const users = ref([])
const userDetail = ref(null)
const filters = ref({ search: '', active: '' })

const fetchUsers = async () => {
    try {
        const params = {}
        if (filters.value.search) params.search = filters.value.search
        if (filters.value.active !== '') params.active = filters.value.active
        const res = await getAdminUsers(params)
        users.value = res.data.users.sort((a, b) => a.id - b.id)
    } catch (err) {
        toast.error('Failed to load users')
        console.error(err)
    }
}

const viewUser = async (id) => {
    try {
        const res = await getUserDetail(id)
        userDetail.value = res.data.user
        new window.bootstrap.Modal(document.getElementById('userModal')).show()
    } catch (err) {
        toast.error('Could not fetch user details')
    }
}

const toggleUserStatus = async (id, newStatus) => {
    try {
        await updateUserStatus(id, { active: newStatus })
        toast.success('User status updated')
        fetchUsers()
    } catch (err) {
        toast.error('Failed to update status')
    }
}

const formatDate = (dateStr) => {
    const d = new Date(dateStr)
    return d.toLocaleString('en-IN', {
        timeZone: 'Asia/Kolkata',
        hour12: true,
        year: 'numeric', month: 'short', day: '2-digit',
        hour: '2-digit', minute: '2-digit'
    })
}

const logout = () => {
    const authStore = useAuthStore()
    authStore.logout()
}

onMounted(fetchUsers)
</script>

<style scoped>
.container {
    margin-top: 70px;
    margin-left: 260px;
}
</style>
