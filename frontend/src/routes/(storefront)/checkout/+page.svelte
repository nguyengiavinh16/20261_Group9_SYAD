<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { ApiError, apiFetch, formatSelectedOptions, formatVnd } from '$lib/api';
	import { cartCount, currentUser, refreshShopInfo, shopInfo } from '$lib/stores/session';

	let cart: any = { items: [], total: 0 };
	let recipient_name = '';
	let phone = '';
	let email = '';
	let address_line = '';
	let ward = '';
	let province = '';
	let payment_method = 'bank_transfer';
	let loading = true;
	let submitting = false;
	let errorMsg = '';

	onMount(async () => {
		loading = true;
		try {
			await refreshShopInfo();
			const cartRes = await apiFetch('/api/cart');
			cart = cartRes.cart;
			if ($currentUser?.shipping_details) {
				const s = $currentUser.shipping_details;
				recipient_name = s.full_name;
				phone = s.phone;
				email = s.email;
				address_line = s.address_line;
				ward = s.ward;
				province = s.province;
			}
			const methods = $shopInfo?.enabled_payment_methods ?? ['bank_transfer', 'cod'];
			if (methods.length > 0 && !methods.includes(payment_method)) {
				payment_method = methods[0];
			}
		} finally {
			loading = false;
		}
	});

	$: shippingFee = $shopInfo?.shipping_fee ?? 0;
	$: grandTotal = (cart.total || 0) + shippingFee;
	$: formComplete =
		recipient_name.trim().length >= 2 &&
		phone.trim().length >= 9 &&
		email.trim().includes('@') &&
		address_line.trim().length >= 2 &&
		province.trim().length >= 1;

	async function handlePlaceOrder() {
		errorMsg = '';
		submitting = true;
		try {
			const fullAddress = [address_line.trim(), ward.trim(), province.trim()].filter(Boolean).join(', ');
			const res = await apiFetch('/api/orders', {
				method: 'POST',
				body: JSON.stringify({
					recipient_name: recipient_name.trim(),
					phone: phone.trim(),
					email: email.trim(),
					shipping_address: fullAddress,
					payment_method
				})
			});
			sessionStorage.setItem(`hs_last_order_${res.order.order_code}`, JSON.stringify(res));
			cartCount.set(0);
			await goto(`/order-placed/${res.order.order_code}`);
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Unable to place order.';
		} finally {
			submitting = false;
		}
	}
</script>

<div class="space-y-6">
	<div class="flex flex-wrap items-center justify-between gap-2">
		<h1 class="text-2xl font-bold text-stone-900">Check Out</h1>
		{#if !$currentUser}
			<a href="/login" class="text-sm font-medium text-brand-600 hover:underline">Log in to use saved details →</a>
		{/if}
	</div>

	{#if loading}
		<div class="py-12 text-center text-sm text-stone-500">Loading checkout...</div>
	{:else if cart.items.length === 0}
		<div class="card p-10 text-center">
			<p class="text-stone-600">Your cart is empty.</p>
			<a href="/" class="btn-primary mt-4">Back to Catalog</a>
		</div>
	{:else}
		<div class="grid grid-cols-1 gap-6 lg:grid-cols-3">
			<form on:submit|preventDefault={handlePlaceOrder} class="card space-y-5 p-6 lg:col-span-2">
				<h2 class="text-lg font-bold text-stone-900">Shipping Information</h2>
				<div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
					<div>
						<label class="block text-sm font-medium text-stone-700" for="rname">Full Name *</label>
						<input id="rname" bind:value={recipient_name} required class="input-field mt-1" />
					</div>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="rphone">Phone Number *</label>
						<input id="rphone" bind:value={phone} required placeholder="09xxxxxxxx" class="input-field mt-1" />
					</div>
					<div class="sm:col-span-2">
						<label class="block text-sm font-medium text-stone-700" for="remail">Email *</label>
						<input id="remail" type="email" bind:value={email} required class="input-field mt-1" />
					</div>
					<div class="sm:col-span-2">
						<label class="block text-sm font-medium text-stone-700" for="raddr">Street Address *</label>
						<input id="raddr" bind:value={address_line} required class="input-field mt-1" />
					</div>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="rward">Ward / Commune</label>
						<input id="rward" bind:value={ward} class="input-field mt-1" />
					</div>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="rprov">Province / City *</label>
						<input id="rprov" bind:value={province} required class="input-field mt-1" />
					</div>
				</div>

				<div class="space-y-2 pt-2">
					<h3 class="text-sm font-semibold text-stone-800">Payment Method</h3>
					{#each $shopInfo?.enabled_payment_methods ?? ['bank_transfer', 'cod'] as method}
						<label class="flex items-center gap-3 rounded-lg border border-stone-200 p-3 cursor-pointer hover:bg-stone-50">
							<input type="radio" bind:group={payment_method} value={method} />
							<span class="text-sm font-medium text-stone-800">
								{method === 'bank_transfer' ? 'Bank Transfer (Manual verification)' : 'Cash on Delivery (COD)'}
							</span>
						</label>
					{/each}
				</div>

				<p class="rounded-lg bg-stone-50 p-3 text-xs text-stone-500">
					Note: Available stock is re-verified atomically when you submit your order.
				</p>

				{#if errorMsg}
					<div class="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">{errorMsg}</div>
				{/if}

				<button type="submit" disabled={!formComplete || submitting} class="btn-primary w-full py-2.5">
					{submitting ? 'Placing Order...' : `Place Order (${formatVnd(grandTotal)})`}
				</button>
			</form>

			<div class="card h-fit space-y-4 p-5">
				<h2 class="text-lg font-bold text-stone-900">Order Summary</h2>
				<div class="divide-y divide-stone-100 text-sm">
					{#each cart.items as item}
						<div class="py-2.5 flex justify-between gap-2">
							<div>
								<p class="font-medium text-stone-800">{item.product_name} × {item.quantity}</p>
								{#if item.selected_options.length > 0}
									<p class="text-xs text-stone-500">{formatSelectedOptions(item.selected_options)}</p>
								{/if}
							</div>
							<span class="font-medium whitespace-nowrap">{formatVnd(item.subtotal)}</span>
						</div>
					{/each}
				</div>
				<div class="border-t border-stone-200 pt-3 space-y-1.5 text-sm">
					<div class="flex justify-between text-stone-600">
						<span>Items Subtotal</span>
						<span>{formatVnd(cart.total)}</span>
					</div>
					<div class="flex justify-between text-stone-600">
						<span>Shipping Fee</span>
						<span>{formatVnd(shippingFee)}</span>
					</div>
					<div class="flex justify-between pt-2 text-base font-bold text-stone-900">
						<span>Total</span>
						<span class="text-brand-700">{formatVnd(grandTotal)}</span>
					</div>
				</div>
			</div>
		</div>
	{/if}
</div>
