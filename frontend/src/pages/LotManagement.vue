<template>
    <div class="d-flex">
        <!-- Sidebar -->
        <AdminSidebar />

        <div class="flex-grow-1">
        <!-- Header -->
        <AdminHeader @logout="logout"/>

        <main class="flex-grow-1 px-4 pt-4" style="margin-left: 250px; margin-top: 64px;">
            <!-- Top Bar -->
            <div class="d-flex justify-content-between align-items-center mb-3">
            <h4 class="mb-0">Parking Lots</h4>
            <button
                class="btn btn-primary"
                data-bs-toggle="modal"
                data-bs-target="#lotModal"
                @click="openAddModal"
            >
                + Add Lot
            </button>
            </div>

            <!-- Lots Table -->
            <table class="table table-bordered">
            <thead class="table-light">
                <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Location</th>
                <th>City</th>
                <th>Capacity</th>
                <th>Status</th>
                <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="lot in lots" :key="lot.id">
                <td>{{ lot.id }}</td>
                <td>{{ lot.name }}</td>
                <td>{{ lot.location }}</td>
                <td>{{ lot.city }}</td>
                <td>{{ lot.capacity }}</td>
                <td>
                    <span :class="['badge', lot.status === 'open' ? 'bg-success' : 'bg-secondary']">
                    {{ lot.status }}
                    </span>
                </td>
                <td>
                    <button class="btn btn-sm btn-info me-1" @click="viewLot(lot.id)">View</button>
                    <button class="btn btn-sm btn-warning me-1" @click="editLot(lot)">Edit</button>
                    <button class="btn btn-sm btn-danger" @click="confirmDelete(lot.id)">Delete</button>
                </td>
                </tr>
            </tbody>
            </table>
        </main>

        <!-- Add/Edit Modal -->
        <div class="modal fade" id="lotModal" tabindex="-1">
            <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                <h5 class="modal-title">{{ isEditing ? 'Edit Lot' : 'Add Lot' }}</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body">
                <form @submit.prevent="submitLot">
                    <div class="mb-2">
                    <label class="form-label">Name</label>
                    <input v-model="lotForm.name" class="form-control" required />
                    </div>
                    <div class="mb-2">
                    <label class="form-label">Location</label>
                    <input v-model="lotForm.location" class="form-control" required />
                    </div>
                    <div class="mb-2">
                    <label class="form-label">City</label>
                    <input v-model="lotForm.city" class="form-control" required />
                    </div>
                    <div class="mb-2">
                    <label class="form-label">Capacity</label>
                    <input v-model.number="lotForm.capacity" type="number" class="form-control" required />
                    </div>
                    <div class="mb-2">
                    <label class="form-label">Pricing Model</label>
                    <select v-model="lotForm.pricing_model" class="form-select">
                        <option value="hourly">Hourly</option>
                        <option value="flat">Flat</option>
                    </select>
                    </div>
                    <div class="mb-2">
                    <label class="form-label">Pricing Rate</label>
                    <input v-model.number="lotForm.pricing_rate" type="number" class="form-control" required />
                    </div>
                    <div class="mb-2">
                    <label class="form-label">Open Time</label>
                    <input v-model="lotForm.open_time" type="time" class="form-control" required />
                    </div>
                    <div class="mb-2">
                    <label class="form-label">Close Time</label>
                    <input v-model="lotForm.close_time" type="time" class="form-control" required />
                    </div>
                    <div class="text-end">
                    <button type="submit" class="btn btn-primary">{{ isEditing ? 'Update' : 'Create' }}</button>
                    </div>
                </form>
                </div>
            </div>
            </div>
        </div>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getAllLots, createLot, updateLot, deleteLot } from '@/services/api'
import AdminSidebar from '@/components/AdminSidebar.vue'
import AdminHeader from '@/components/AdminHeader.vue'
import { useAuthStore } from '@/store/auth'
import { toast } from 'vue3-toastify'

const router = useRouter()
const lots = ref([])
const isEditing = ref(false)
const lotForm = ref({
    name: '',
    location: '',
    city: '',
    capacity: 0,
    pricing_model: 'hourly',
    pricing_rate: 0,
    open_time: '',
    close_time: ''
})
let editingId = null

const fetchLots = async () => {
    try {
        const res = await getAllLots()
        lots.value = res.data.lots
    } catch (err) {
        toast.error('Error fetching lots')
        console.error(err)
    }
    }

const openAddModal = () => {
    isEditing.value = false
    editingId = null
    Object.assign(lotForm.value, {
        name: '',
        location: '',
        city: '',
        capacity: 0,
        pricing_model: 'hourly',
        pricing_rate: 0,
        open_time: '',
        close_time: ''
    })
}

const editLot = (lot) => {
    isEditing.value = true
    editingId = lot.id
    Object.assign(lotForm.value, { ...lot })
    const modal = new window.bootstrap.Modal(document.getElementById('lotModal'))
    modal.show()
}

const submitLot = async () => {
    try {
        if (isEditing.value) {
        await updateLot(editingId, lotForm.value)
        toast.success('Lot updated')
        } else {
        await createLot(lotForm.value)
        toast.success('Lot created')
        }
        window.bootstrap.Modal.getInstance(document.getElementById('lotModal')).hide()
        fetchLots()
    } catch (err) {
        toast.error('Operation failed')
        console.error(err)
    }
}

const confirmDelete = async (lotId) => {
    if (confirm('Are you sure to delete this lot?')) {
        try {
        await deleteLot(lotId)
        toast.success('Lot deleted')
        fetchLots()
        } catch (err) {
        toast.error('Delete failed')
        }
    }
}

const viewLot = (id) => {
    router.push(`/admin/lots/${id}/spots`)
}

const logout = () => {
    const authStore = useAuthStore()
    authStore.logout()
}

onMounted(fetchLots)
</script>
