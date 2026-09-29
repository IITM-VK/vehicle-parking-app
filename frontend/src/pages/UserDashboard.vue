<template>
    <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary" role="status"></div>
        <p class="mt-2 text-muted">Loading your dashboard...</p>
    </div>
    <div v-else>
        <!-- ALL existing content rows go here -->
        <div class="dashboard">
        <Navbar />
        <div class="container py-4">
        <!-- Summary Cards -->
        <div class="row g-4 mb-4">
            <div class="col-md-3" v-for="card in summaryCards" :key="card.title">
            <div class="card shadow h-100">
                <div class="card-body">
                <div class="d-flex align-items-center">
                    <i :class="card.icon" class="me-3 fs-3 text-primary"></i>
                    <div>
                    <h6 class="mb-0">{{ card.title }}</h6>
                    <h4 class="fw-bold">{{ card.value }}</h4>
                    </div>
                </div>
                </div>
            </div>
            </div>
        </div>

        <!-- Reservations Section -->
        <section class="mb-5">
            <h4 class="mb-3">Reservations</h4>
            <ul class="nav nav-tabs mb-2">
            <li class="nav-item" v-for="t in ['All', 'Recent', 'Past']" :key="t">
                <button class="nav-link" :class="{ active: tab === t }" @click="tab = t">{{ t }}</button>
            </li>
            </ul>
            <div class="table-responsive">
            <table class="table table-bordered table-hover small">
                <thead class="table-light">
                <tr>
                    <th>S.No.</th><th>Booking ID</th><th>Start</th><th>End</th><th>Lot Name</th><th>Location</th>
                    <th>Spot No.</th><th>Type</th><th>Vehicle No.</th><th>Total Cost</th>
                    <th>Extended</th><th>Status</th><th>Actions</th>
                </tr>
                </thead>
                <tbody>
                <tr v-for="(r, index) in filteredReservations" :key="r.id">
                    <td>{{index +1}}</td>
                    <td>{{ r.id }}</td>
                    <td>{{ formatDate(r.start_time) }}</td>
                    <td>{{ formatDate(r.end_time) }}</td>
                    <td>{{ r.lot }}</td>
                    <td>{{ r.location || '-' }}</td>
                    <td>{{ r.spot_number }}</td>
                    <td>{{ r.spot_type }}</td>
                    <td>{{ r.vehicle }}</td>
                    <td>₹{{ r.total_cost }}</td>
                    <td>{{ r.extended ? 'Yes' : 'No' }}</td>
                    <td><span class="badge bg-secondary">{{ r.status }}</span></td>
                    <td>
                    <button v-if="r.status === 'confirmed'" class="btn btn-sm btn-outline-success me-1" @click="startReservation(r.id)">Start</button>
                    <button v-if="['confirmed', 'ongoing'].includes(r.status)" class="btn btn-sm btn-outline-warning me-1" @click="extendReservation(r.id)">Extend</button>
                    <button v-if="r.status === 'ongoing'" class="btn btn-sm btn-outline-info me-1" @click="completeReservation(r.id)">Complete</button>
                    <button v-if="r.status === 'confirmed'" class="btn btn-sm btn-outline-danger me-1" @click="cancelReservation(r.id)">Cancel</button>
                    </td>
                </tr>
                </tbody>
            </table>
            </div>
        </section>

        <!-- Vehicles Section -->
        <section class="mb-5">
            <h4 class="mb-3">Vehicles</h4>
            <table class="table table-striped small">
            <thead>
                <tr>
                <th>S.No.</th><th>Vehicle No.</th><th>Type</th><th>Brand</th><th>Model</th><th>Color</th><th>Actions</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="(v, index) in vehicles" :key="v.id">
                <td>{{ index + 1 }}</td>
                <td>{{ v.license_plate }}</td>
                <td>{{ v.vehicle_type }}</td>
                <td>{{ v.brand }}</td>
                <td>{{ v.model }}</td>
                <td>{{ v.color }}</td>
                <td>
                    <button class="btn btn-sm btn-outline-success me-1" @click="editVehicle(v)">Edit</button>
                    <button class="btn btn-sm btn-outline-danger" @click="deleteVehicle(v.id)">Delete</button>
                </td>
                </tr>
            </tbody>
            </table>
            <button class="btn btn-primary mt-3" @click="showVehicleModal = true">Add Vehicle</button>
        </section>

        <!-- Subscriptions Section -->
        <section class="mb-5">
            <h4 class="mb-3">Subscriptions</h4>
            <table class="table table-bordered small">
            <thead>
                <tr>
                <th>S.No.</th><th>Subscription ID</th><th>Lot Name</th><th>Type</th><th>Fee</th><th>Start Date</th><th>End Date</th><th>Status</th><th>Actions</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="(s, index) in subscriptions" :key="s.id">
                <td>{{ index + 1 }}</td>
                <td>{{ s.id }}</td>
                <td>{{ s.lot_name }}</td>
                <td>{{ s.type }}</td>
                <td>₹{{ s.fee }}</td>
                <td>{{ formatDate(s.start_date) }}</td>
                <td>{{ formatDate(s.end_date) }}</td>
                <td><span class="badge bg-info">{{ s.status }}</span></td>
                <td>
                    <button v-if="s.status === 'active'" class="btn btn-sm btn-outline-danger" @click="cancelSubscription(s.id)">Cancel</button>
                </td>
                </tr>
            </tbody>
            </table>
            <button class="btn btn-primary mt-3" @click="subscribeNow">Buy Subscription</button>
        </section>

        <!-- Payments Section -->
        <section class="mb-5">
            <h4 class="mb-3">Payment History</h4>
            <table class="table table-striped small">
            <thead>
                <tr>
                <th>S.No.</th><th>Payment ID</th><th>Amount</th><th>Method</th><th>Date & Time</th><th>Status</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="(p, index) in payments" :key="p.id">
                <td>{{ index + 1 }}</td>
                <td>{{ p.id }}</td>
                <td>₹{{ p.amount }}</td>
                <td>{{ p.payment_method }}</td>
                <td>{{ formatDate(p.payment_time) }}</td>
                <td><span class="badge bg-success">{{ p.payment_status }}</span></td>
                </tr>
            </tbody>
            </table>
        </section>

        <!-- Export Section -->
        <section>
            <h4 class="mb-3">Exports</h4>
            <button class="btn btn-primary mb-3" @click="triggerExport">Download Data</button>
            <table class="table table-bordered small">
            <thead><tr><th>S.No.</th><th>Date & Time</th><th>Status</th><th>Download</th></tr></thead>
            <tbody>
                <tr v-for="(r, index) in reports" :key="r.id">
                <td>{{ index + 1 }}</td>
                <td>{{ formatDate(r.created_at) }}</td>
                <td>{{ r.status }}</td>
                <td>
                    <button v-if="r.download_url" class="btn btn-sm btn-outline-success"
                            @click="downloadExport(r.id, r.created_at)">
                    Download
                    </button>
                    <span v-else class="text-muted">Pending</span>
                </td>
                </tr>
            </tbody>
            </table>
        </section>

        <!-- Vehicle Modal -->
        <div class="modal fade" :class="{ show: showVehicleModal }" style="display: block;" v-if="showVehicleModal">
            <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                <h5 class="modal-title">{{ editMode ? 'Edit Vehicle' : 'Add Vehicle' }}</h5>
                <button type="button" class="btn-close" @click="closeVehicleModal"></button>
                </div>
                <div class="modal-body">
                <form @submit.prevent="saveVehicle">
                    <div class="mb-2"><input v-model="vehicleForm.license_plate" required class="form-control" placeholder="Vehicle No."></div>
                    <div class="mb-2">
                    <select v-model="vehicleForm.vehicle_type" required class="form-select">
                        <option disabled value="">Select Vehicle Type</option>
                        <option v-for="type in vehicleTypes" :key="type" :value="type">
                        {{ type.replaceAll('_', ' ').replace(/\b\w/g, l => l.toUpperCase()) }}
                        </option>
                    </select>
                    </div>
                    <div class="mb-2"><input v-model="vehicleForm.brand" required class="form-control" placeholder="Brand"></div>
                    <div class="mb-2"><input v-model="vehicleForm.model" required class="form-control" placeholder="Model"></div>
                    <div class="mb-2"><input v-model="vehicleForm.color" required class="form-control" placeholder="Color"></div>
                    <button class="btn btn-primary" type="submit">{{ editMode ? 'Update' : 'Add' }}</button>
                </form>
                </div>
            </div>
            </div>
        </div>
        <!-- Subscription Modal -->
        <div class="modal fade" v-if="showSubModal" :class="{ show: showSubModal }" style="display:block; background:rgba(0,0,0,.5);">
            <div class="modal-dialog"><div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title">Buy Subscription</h5>
                    <button class="btn-close" @click="showSubModal=false"></button>
                </div>
                <div class="modal-body">
                    <div class="mb-3">
                        <label class="form-label">Parking Lot</label>
                        <select v-model="subForm.lot_id" class="form-select">
                            <option value="" disabled>Select a lot</option>
                            <option v-for="lot in availableLots" :key="lot.id" :value="lot.id">
                                {{ lot.name }} — {{ lot.city }}
                            </option>
                        </select>
                    </div>
                    <div class="mb-3">
                        <label class="form-label">Type</label>
                        <select v-model="subForm.type" class="form-select">
                            <option value="monthly">Monthly</option>
                            <option value="yearly">Yearly (15% off)</option>
                        </select>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn btn-secondary" @click="showSubModal=false">Cancel</button>
                    <button class="btn btn-primary" @click="confirmSubscription">Subscribe</button>
                </div>
            </div></div>
        </div>
        </div>
        <Footer />
    </div>
    </div>
</template>

<script>
import Navbar from '@/components/Navbar.vue'
import Footer from '@/components/Footer.vue'
import { getUserDashboard, getReservations, getVehicles, getVehicleTypes, getSubscriptions, getPayments, getExportList, triggerExport, downloadExport, addVehicle, updateVehicle, deleteVehicle, createSubscription, cancelSubscription, reservationAction, getUserLots } from '@/services/api'
import { toast } from 'vue3-toastify'

export default {
    components: { Navbar, Footer },
    data() {
        return {
        loading: true,
        showSubModal: false,
        availableLots: [],
        subForm: {
            lot_id: '',
            type: 'monthly'
        },
        summary: {},
        reservations: [],
        vehicles: [],
        vehicleTypes: [],
        subscriptions: [],
        payments: [],
        reports: [],
        tab: 'All',
        showVehicleModal: false,
        editMode: false,
        vehicleForm: {
            id: null,
            license_plate: '',
            vehicle_type: '',
            brand: '',
            model: '',
            color: ''
        }
        }
    },
    computed: {
        summaryCards() {
        return [
            { title: 'Active Reservations', value: this.summary.active_reservations, icon: 'bi bi-calendar-check' },
            { title: 'Upcoming Reservations', value: this.summary.upcoming_reservations, icon: 'bi bi-clock' },
            { title: 'Completed', value: this.summary.total_completed, icon: 'bi bi-check-circle' },
            { title: 'Total Spent', value: `₹${this.summary.total_spent}`, icon: 'bi bi-wallet2' },
            { title: 'Vehicles Registered', value: this.summary.vehicle_count, icon: 'bi bi-car-front' },
            this.summary.active_subscription
            ? { title: 'Active Subscription', value: this.summary.active_subscription.lot, icon: 'bi bi-ticket-perforated' }
            : null
        ].filter(Boolean)
        },
        filteredReservations() {
        const now = new Date()
        return this.reservations.filter(r => {
            const start = new Date(r.start_time)
            if (this.tab === 'Recent') return start >= now
            if (this.tab === 'Past') return start < now
            return true
        })
        }
    },
    methods: {
        formatDate(dateStr) {
        const utc = new Date(dateStr)
        return utc.toLocaleString('en-IN', {
            timeZone: 'Asia/Kolkata',
            hour12: true,
            year: 'numeric', month: 'short', day: '2-digit',
            hour: '2-digit', minute: '2-digit'
        })
        },

        getAbsoluteUrl(path) {
            return `http://localhost:5000${path}`
        },

        async triggerExport() {
        const { data } = await triggerExport()
        toast.info(data.message)
        setTimeout(() => this.fetchReports(), 3000)
        },

        async downloadExport(id, createdAt) {
        const { data: blob } = await downloadExport(id)
        const url = URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url; a.download = `ParkingHistory_${id}.csv`
        document.body.appendChild(a); a.click()
        document.body.removeChild(a); URL.revokeObjectURL(url)
        },

        async fetchReports() {
        const { data } = await getExportList()
        this.reports = data.exports || []
        },

        async fetchData() {
        this.loading = true
        try {
            const [s, r, v, sub, pay] = await Promise.all([
                getUserDashboard(), getReservations(), getVehicles(),
                getSubscriptions(), getPayments()
            ])
            this.summary        = s.data.data
            this.reservations   = r.data.reservations || []
            this.vehicles       = v.data.vehicles || []
            this.subscriptions  = sub.data.subscriptions || []
            this.payments       = pay.data.payments || []
        } catch { toast.error('Failed to load dashboard') }
        finally { this.loading = false }
        },

        async startReservation(id) {
        try {
            await userApi.put(`/reservations/${id}`, { action: 'start' })
            toast.info("Reservation started.")
            this.fetchData()
        } catch {
            toast.error("Failed to start reservation.")
        }
        },
        async completeReservation(id) {
        try {
            await userApi.put(`/reservations/${id}`, { action: 'complete' })
            toast.info("Reservation completed.")
            this.fetchData()
        } catch {
            toast.error("Failed to complete reservation.")
        }
        },

        async cancelReservation(id) {
        try {
            await userApi.put(`/reservations/${id}`, { action: 'cancel' })
            toast.info("Reservation cancelled.")
            this.fetchData()
        } catch {
            toast.error("Failed to cancel reservation.")
        }
        },

        async extendReservation(id) {
        const newEnd = prompt("Enter new end time (YYYY-MM-DDTHH:mm)")
        if (!newEnd) return
        try {
            const local = new Date(newEnd)
            const utcISOString = new Date(local.getTime() - local.getTimezoneOffset() * 60000).toISOString()
            await reservationAction(id, {
            action: 'extend',
            new_end_time: utcISOString
            })
            toast.info("Reservation extended.")
            this.fetchData()
        } catch {
            toast.error("Failed to extend reservation.")
        }
        },

        async fetchVehicleTypes() {
        try {
            const { data } = await getVehicleTypes()
            this.vehicleTypes = data.types
        } catch {
            toast.error("Failed to fetch vehicle types")
        }
        },
        async saveVehicle() {
        try {
            if (this.editMode) {
            await userApi.put(`/vehicles/${this.vehicleForm.id}`, this.vehicleForm)
            toast.info("Vehicle updated.")
            } else {
            await userApi.post(`/vehicles`, this.vehicleForm)
            toast.info("Vehicle added.")
            }
            this.fetchData()
            this.closeVehicleModal()
        } catch {
            toast.error("Error saving vehicle.")
        }
        },
        async deleteVehicle(id) {
        if (!confirm("Are you sure you want to delete this vehicle?")) return
        try {
            await userApi.delete(`/vehicles/${id}`)
            toast.info("Vehicle deleted.")
            this.fetchData()
        } catch {
            toast.error("Failed to delete vehicle.")
        }
        },
        editVehicle(v) {
        this.editMode = true
        this.vehicleForm = { ...v }
        this.showVehicleModal = true
        },
        closeVehicleModal() {
        this.vehicleForm = { id: null, license_plate: '', vehicle_type: '', brand: '', model: '', color: '' }
        this.showVehicleModal = false
        this.editMode = false
        },

        async subscribeNow() {
        const { data } = await getUserLots()
        this.availableLots = data.lots || []
        this.showSubModal = true
        },

        async confirmSubscription() {
            if (!this.subForm.lot_id) { toast.warn('Select a lot first'); return }
            await createSubscription({ lot_id: this.subForm.lot_id, subscription_type: this.subForm.type })
            toast.success('Subscription activated!')
            this.showSubModal = false
            this.fetchData()
        },

        async cancelSubscription(id) {
        try {
            await userApi.put(`/subscriptions/${id}`)
            toast.info("Subscription cancelled.")
            this.fetchData()
        } catch {
            toast.error("Failed to cancel subscription.")
        }
        }
    },
    mounted() {
        this.fetchData()
        this.fetchReports()
        this.fetchVehicleTypes()
    }
}
</script>

<style scoped>
.dashboard {
    background-color: #f8f9fa;
}
.table th, .table td {
    vertical-align: middle;
}
.nav-tabs .nav-link.active {
    background-color: #0d6efd;
    color: white;
}
.modal {
    background-color: rgba(0, 0, 0, 0.5);
}
.modal-dialog {
    margin-top: 10%;
}
</style>
