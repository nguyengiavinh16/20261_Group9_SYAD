<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/stores';
	import { goto } from '$app/navigation';
	import { ApiError, apiFetch } from '$lib/api';

	let order: any = null;
	let carrierApiEnabled = false;
	let carrier = 'GHN';
	let trackingCode = '';
	let errorMsg = '';
	let loading = true;
	let submitting = false;

	$: orderId = Number($page.params.id);

	onMount(async () => {
		loading = true;
		try {
			const res = await apiFetch(`/api/admin/orders/${orderId}`);
			order = res.order;
			carrierApiEnabled = res.carrier_api_enabled;
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Unable to load order.';
		} finally {
			loading = false;
		}
	});

	async function handleManualShip() {
		errorMsg = '';
		submitting = true;
		try {
			await apiFetch(`/api/admin/orders/${orderId}/ship`, {
				method: 'POST',
				body: JSON.stringify({ carrier: carrier.trim(), tracking_code: trackingCode.trim() })
			});
			await goto(`/admin/orders/${orderId}`);
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Unable to record shipment.';
		} finally {
			submitting = false;
		}
	}

	async function handleApiShip() {
		errorMsg = '';
		submitting = true;
		try {
			await apiFetch(`/api/admin/orders/${orderId}/ship-via-api`, { method: 'POST' });
			await goto(`/admin/orders/${orderId}`);
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Carrier API shipment failed.';
		} finally {
			submitting = false;
		}
	}
</script>

<div class="mx-auto max-w-2xl space-y-6">
	<h1 class="text-2xl font-bold text-stone-900">Ship Order</h1>

	{#if loading}
		<div class="py-10 text-center text-sm text-stone-500">Loading...</div>
	{:else if order}
		<div class="card space-y-5 p-6">
			<div class="rounded-lg bg-stone-50 p-4 text-sm space-y-1">
				<p>Order Code: <strong>{order.order_code}</strong></p>
				<p>Recipient: <strong>{order.recipient_name}</strong> ({order.phone})</p>
				<p class="text-stone-600">Destination: {order.shipping_address}</p>
			</div>

			<form on:submit|preventDefault={handleManualShip} class="space-y-4">
				<div>
					<label class="block text-sm font-medium text-stone-700" for="car">Carrier *</label>
					<input id="car" bind:value={carrier} required placeholder="GHN / GHTK / Viettel Post" class="input-field mt-1" />
				</div>
				<div>
					<label class="block text-sm font-medium text-stone-700" for="tc">Tracking Code *</label>
					<input id="tc" bind:value={trackingCode} required placeholder="Enter carrier tracking code" class="input-field mt-1" />
				</div>

				{#if errorMsg}
					<div class="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{errorMsg}</div>
				{/if}

				<div class="flex flex-wrap gap-3">
					<button type="submit" disabled={submitting || !trackingCode.trim()} class="btn-primary">
						Confirm Manual Shipment
					</button>
					<a href="/admin/orders/{orderId}" class="btn-secondary">Cancel</a>
				</div>
			</form>

			<div class="border-t border-stone-200 pt-4">
				<h2 class="text-sm font-bold text-stone-800">Shipping Provider API</h2>
				{#if carrierApiEnabled}
					<p class="mt-1 text-xs text-stone-600">A carrier API is enabled in Shop Settings. You can create the shipment automatically:</p>
					<button type="button" disabled={submitting} on:click={handleApiShip} class="btn-secondary mt-3">
						Create Shipment via API
					</button>
				{:else}
					<p class="mt-1 text-xs text-stone-500">
						Shipping provider is currently set to Manual. Configure a carrier API in
						<a href="/admin/settings/shop" class="font-semibold text-brand-600 underline">Shop Settings</a> to enable automatic waybills.
					</p>
				{/if}
			</div>
		</div>
	{/if}
</div>
