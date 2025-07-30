<template>
    <div class="home-container">
        <Header />
        <section class="hero text-center py-5 bg-light">
        <div class="container">
            <h1 class="display-5 fw-bold">Welcome to <span class="text-primary">Parkary</span></h1>
            <p class="lead text-muted mt-3">
            Seamless Smart Parking Management for Campuses, Cities, and Corporates.
            </p>
            <div class="mt-4">
            <router-link to="/register" class="btn btn-primary btn-lg me-3">Get Started</router-link>
            <router-link to="/login" class="btn btn-outline-primary btn-lg">Login</router-link>
            </div>
        </div>
        </section>

        <section class="how-it-works py-5">
        <div class="container text-center">
            <h2 class="fw-semibold mb-4">How it Works</h2>
            <div class="row g-4">
            <div class="col-md-4">
                <div class="card h-100 shadow-sm">
                <div class="card-body">
                    <h5 class="card-title">1. Register</h5>
                    <p class="card-text">Create your Parkary account in seconds with a secure signup process.</p>
                </div>
                </div>
            </div>
            <div class="col-md-4">
                <div class="card h-100 shadow-sm">
                <div class="card-body">
                    <h5 class="card-title">2. Reserve</h5>
                    <p class="card-text">Select your preferred parking lot and reserve a spot instantly.</p>
                </div>
                </div>
            </div>
            <div class="col-md-4">
                <div class="card h-100 shadow-sm">
                <div class="card-body">
                    <h5 class="card-title">3. Park</h5>
                    <p class="card-text">Navigate easily, park your vehicle, and enjoy a hassle-free experience.</p>
                </div>
                </div>
            </div>
            </div>
        </div>
        </section>

        <Footer />
    </div>
</template>

<script>
import Header from '@/components/Header.vue'
import Footer from '@/components/Footer.vue'

export default {
    name: 'HomePage',
    components: { Header, Footer }
}
</script>

<style scoped>
.hero {
    background: linear-gradient(to right, #f1f5f9, #ffffff);
    }

    .card-title {
    font-weight: 600;
    }

    .card-text {
    font-size: 0.95rem;
    color: #555;
    }
</style>
