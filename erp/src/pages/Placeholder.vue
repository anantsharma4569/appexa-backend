<script setup>
/**
 * Screens in the design that have no doctype behind them yet — mostly the GST
 * returns and the reports. Saying so plainly beats a blank page or a dead
 * link, and it names where the work will come from.
 */
defineProps({ screen: { type: Object, required: true } })

const SOURCE = {
  gstr1: 'India Compliance — GSTR-1 filing',
  gstr3b: 'India Compliance — GSTR-3B',
  eway: 'India Compliance — e-Waybill',
  reg: 'ERPNext — Sales and Purchase registers',
  outs: 'ERPNext — Accounts Receivable / Payable ageing',
  schh: 'Custom: Schedule H / H1 register, specific to pharma',
  opening: 'ERPNext — Opening Invoice Creation Tool',
}
</script>

<template>
  <section class="screen">
    <header>
      <h1>{{ screen.label }}</h1>
      <p class="muted sub">{{ screen.group }}</p>
    </header>

    <div class="card panel">
      <h2>Not built yet</h2>
      <p class="muted">
        This screen is in the design but has nothing behind it in the app so far.
      </p>
      <p v-if="SOURCE[screen.id]" class="muted">
        It will be served by <strong>{{ SOURCE[screen.id] }}</strong>.
      </p>
    </div>
  </section>
</template>

<style scoped>
.screen {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 18px 24px;
}
h1 {
  font-size: 20px;
  font-weight: 700;
}
.sub {
  margin: 4px 0 0;
  font-size: 13px;
}
.panel {
  padding: 24px;
  max-width: 560px;
}
.panel h2 {
  font-size: 15px;
  margin-bottom: 8px;
}
.panel p {
  margin: 0 0 8px;
  font-size: 13px;
  line-height: 1.6;
}
</style>
