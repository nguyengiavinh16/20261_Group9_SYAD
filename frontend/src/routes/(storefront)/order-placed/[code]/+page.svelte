<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/stores';
	import { formatDateTime, formatVnd } from '$lib/api';

	let order: any = null;
	let instructions: any = null;

	onMount(() => {
		const code = $page.params.code;
		const cached = sessionStorage.getItem(`hs_last_order_${code}`);
		if (cached) {
			const parsed = JSON.parse(cached);
			order = parsed.order;
			instructions = parsed.payment_instructions;
		}
	});
</script>

<div class="mx-auto max-w-2xl space-y-6">
	<div class="card p-6 sm:p-8 space-y-5">
		<div class="flex items-center gap-3">
			<div class="flex h-10 w-10 items-center justify-center rounded-full bg-emerald-100 text-emerald-700 font-bold">✓</div>
			<div>
				<h1 class="text-xl font-bold text-stone-900">Order Placed Successfully!</h1>
				<p class="text-sm text-stone-500">A confirmation email has been sent to {order?.email ?? 'your email'}.</p>
			</div>
		</div>

		{#if order}
			<div class="rounded-lg bg-stone-50 p-4 text-sm space-y-1.5">
				<div class="flex justify-between"><span class="text-stone-500">Order Code:</span><span class="font-bold text-stone-900">{order.order_code}</span></div>
				<div class="flex justify-between"><span class="text-stone-500">Order Status:</span><span class="font-medium text-brand-700">{order.status}</span></div>
				<div class="flex justify-between"><span class="text-stone-500">Total Amount:</span><span class="font-bold text-stone-900">{formatVnd(order.total)}</span></div>
			</div>

			{#if instructions?.method === 'bank_transfer'}
				<div class="rounded-xl border border-brand-200 bg-brand-50 p-5 space-y-2 text-sm">
					<h2 class="font-bold text-brand-900">Bank Transfer Instructions</h2>
					<p><span class="text-stone-600">Bank:</span> <strong>{instructions.bank_name}</strong></p>
					<p><span class="text-stone-600">Account Number:</span> <strong>{instructions.bank_account_number}</strong></p>
					<p><span class="text-stone-600">Account Holder:</span> <strong>{instructions.bank_account_holder}</strong></p>
					<p><span class="text-stone-600">Amount:</span> <strong>{formatVnd(instructions.amount)}</strong></p>
					<p><span class="text-stone-600">Transfer Reference:</span> <strong class="text-brand-700">{instructions.transfer_reference}</strong></p>
					<p class="text-xs text-stone-500 pt-1">Payment deadline: {formatDateTime(instructions.payment_deadline)}</p>
				</div>
			{:else}
				<div class="rounded-xl border border-stone-200 bg-stone-50 p-5 text-sm text-stone-700">
					<strong>Cash on Delivery:</strong> Pay {formatVnd(order.total)} when you receive your order.
				</div>
			{/if}
		{:else}
			<p class="text-sm text-stone-600">Order code: <strong>{$page.params.code}</strong>. Use Track Order to check its live status.</p>
		{/if}

		<div class="flex flex-wrap gap-3 pt-2">
			<a href="/track-order" class="btn-primary">Track Order</a>
			<a href="/" class="btn-secondary">Continue Shopping</a>
		</div>
	</div>
</div>
