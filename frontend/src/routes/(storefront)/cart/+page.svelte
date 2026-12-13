<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { ApiError, apiFetch, formatVnd } from '$lib/api';
	import { cartCount } from '$lib/stores/session';

	let cart: any = { items: [], total: 0, item_count: 0 };
	let notice = '';
	let errorMsg = '';
	let loading = true;

	async function loadCart() {
		loading = true;
		try {
			const res = await apiFetch('/api/cart');
			cart = res.cart;
			cartCount.set(cart.item_count);
		} finally {
			loading = false;
		}
	}

	onMount(loadCart);

	async function updateQuantity(cartItemId: number, newQty: number) {
		notice = '';
		errorMsg = '';
		if (newQty < 1) return;
		try {
			const res = await apiFetch(`/api/cart/items/${cartItemId}`, {
				method: 'PUT',
				body: JSON.stringify({ quantity: newQty })
			});
			cart = res.cart;
			cartCount.set(cart.item_count);
			if (res.notice) notice = res.notice;
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Unable to update quantity.';
		}
	}

	async function removeItem(cartItemId: number) {
		notice = '';
		errorMsg = '';
		const res = await apiFetch(`/api/cart/items/${cartItemId}`, { method: 'DELETE' });
		cart = res.cart;
		cartCount.set(cart.item_count);
	}
</script>

<div class="space-y-6">
	<h1 class="text-2xl font-bold text-stone-900">Shopping Cart</h1>

	{#if loading}
		<div class="py-12 text-center text-sm text-stone-500">Loading cart...</div>
	{:else if cart.items.length === 0}
		<div class="card p-12 text-center">
			<p class="text-base text-stone-600">Your shopping cart is empty.</p>
			<a href="/" class="btn-primary mt-4">Continue Shopping</a>
		</div>
	{:else}
		{#if notice}
			<div class="rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800">{notice}</div>
		{/if}
		{#if errorMsg}
			<div class="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">{errorMsg}</div>
		{/if}

		<div class="grid grid-cols-1 gap-6 lg:grid-cols-3">
			<div class="card overflow-x-auto lg:col-span-2">
				<table class="w-full text-left text-sm">
					<thead class="border-b border-stone-200 bg-stone-50 text-xs uppercase text-stone-500">
						<tr>
							<th class="px-4 py-3">Product</th>
							<th class="px-4 py-3">Unit Price</th>
							<th class="px-4 py-3">Quantity</th>
							<th class="px-4 py-3">Total</th>
							<th class="px-4 py-3"></th>
						</tr>
					</thead>
					<tbody class="divide-y divide-stone-200">
						{#each cart.items as item}
							<tr>
								<td class="px-4 py-4">
									<a href="/products/{item.product_id}" class="font-semibold text-stone-900 hover:text-brand-600">
										{item.product_name}
									</a>
									{#if item.selected_options.length > 0}
										<ul class="mt-1 space-y-0.5 text-xs text-stone-500">
											{#each item.selected_options as opt}
												<li>{opt.option_name}: <span class="text-stone-700">{opt.value}</span></li>
											{/each}
										</ul>
									{/if}
								</td>
								<td class="px-4 py-4 whitespace-nowrap">{formatVnd(item.unit_price)}</td>
								<td class="px-4 py-4">
									<div class="flex items-center gap-1.5">
										<button
											type="button"
											on:click={() => updateQuantity(item.cart_item_id, item.quantity - 1)}
											class="h-7 w-7 rounded border border-stone-300 hover:bg-stone-100"
										>-</button>
										<span class="w-8 text-center font-medium">{item.quantity}</span>
										<button
											type="button"
											on:click={() => updateQuantity(item.cart_item_id, item.quantity + 1)}
											class="h-7 w-7 rounded border border-stone-300 hover:bg-stone-100"
										>+</button>
									</div>
								</td>
								<td class="px-4 py-4 font-semibold whitespace-nowrap">{formatVnd(item.subtotal)}</td>
								<td class="px-4 py-4 text-right">
									<button type="button" on:click={() => removeItem(item.cart_item_id)} class="text-xs text-red-600 hover:underline">
										Remove
									</button>
								</td>
							</tr>
						{/each}
					</tbody>
				</table>
			</div>

			<div class="card h-fit space-y-4 p-5">
				<h2 class="text-lg font-bold text-stone-900">Order Summary</h2>
				<div class="flex justify-between text-sm text-stone-600">
					<span>Subtotal</span>
					<span class="font-medium text-stone-900">{formatVnd(cart.total)}</span>
				</div>
				<div class="flex justify-between text-sm text-stone-600">
					<span>Shipping fee</span>
					<span>At checkout</span>
				</div>
				<div class="border-t border-stone-200 pt-3 flex justify-between text-base font-bold text-stone-900">
					<span>Estimated Total</span>
					<span class="text-brand-700">{formatVnd(cart.total)}</span>
				</div>
				<button type="button" on:click={() => goto('/checkout')} class="btn-primary w-full py-2.5">
					Check Out
				</button>
				<a href="/" class="btn-secondary w-full">Continue Shopping</a>
			</div>
		</div>
	{/if}
</div>
