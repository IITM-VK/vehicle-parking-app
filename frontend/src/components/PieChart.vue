<template>
    <div v-if="chartData">
        <Pie :data="chartData" :options="options" :height="height" />
    </div>
</template>

<script>
import {
    Chart as ChartJS,
    Title,
    Tooltip,
    Legend,
    ArcElement,
} from 'chart.js'
import { Pie } from 'vue-chartjs'

ChartJS.register(Title, Tooltip, Legend, ArcElement)

export default {
    name: 'PieChart',
    components: { Pie },
    props: {
        chartData: Object,
        options: Object,
        height: Number,
    },
}
</script>
