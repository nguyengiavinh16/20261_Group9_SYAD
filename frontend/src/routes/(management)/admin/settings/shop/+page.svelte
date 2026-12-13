<script lang="ts">
	import { onMount } from 'svelte';
	import { ApiError, apiFetch } from '$lib/api';
	import { refreshShopInfo } from '$lib/stores/session';

	let form: any = {
		shop_name: '',
		shop_address: '',
		shop_phone: '',
		shop_email: '',
		payment_provider: 'manual',
		bank_transfer_enabled: true,
		cod_enabled: true,
		bank_name: '',
		bank_account_number: '',
		bank_account_holder: '',
		payment_time_limit_hours: 24,
		shipping_provider: 'manual',
		shipping_fee: 30000,
		low_stock_threshold: 5,
		review_moderation: 'manual',
		privacy_policy: '',
		return_policy: ''
	};

	let loading = true;
	let saving = false;
	let errorMsg = '';
	let successMsg = '';

	async function loadSettings() {
		loading = true;
		errorMsg = '';
		try {
			const res = await apiFetch('/api/admin/settings/shop');
			const s = res.settings;
			delete s.enabled_payment_methods;
			form = s;
		} finally {
			loading = false;
		}
	}

	onMount(loadSettings);

	async function handleSave() {
		errorMsg = '';
		successMsg = '';
		saving = true;
		try {
			await apiFetch('/api/admin/settings/shop', {
				method: 'PUT',
				body: JSON.stringify({
					...form,
					payment_time_limit_hours: Number(form.payment_time_limit_hours),
					shipping_fee: Number(form.shipping_fee),
					low_stock_threshold: Number(form.low_stock_threshold)
				})
			});
			await refreshShopInfo();
			successMsg = 'Shop settings saved successfully.';
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Unable to save settings.';
		} finally {
			saving = false;
		}
	}
</script>

<div class="mx-auto max-w-4xl space-y-6">
	<div>
		<h1 class="text-2xl font-bold text-stone-900">Shop Settings (A1)</h1>
		<p class="mt-1 text-sm text-stone-600">
			Manage general shop information, payment provider & bank details, shipping provider & fee, and storefront policies.
		</p>
	</div>

	{#if loading}
		<div class="py-10 text-center text-sm text-stone-500">Loading settings...</div>
	{:else}
		<form on:submit|preventDefault={handleSave} class="space-y-6">
			<section class="card space-y-4 p-6">
				<h2 class="text-base font-bold text-stone-900">General Information & Rules</h2>
				<div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
					<div>
						<label class="block text-sm font-medium text-stone-700" for="sn">Shop Name *</label>
						<input id="sn" bind:value={form.shop_name} required class="input-field mt-1" />
					</div>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="sp">Contact Phone *</label>
						<input id="sp" bind:value={form.shop_phone} required class="input-field mt-1" />
					</div>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="se">Contact Email *</label>
						<input id="se" type="email" bind:value={form.shop_email} required class="input-field mt-1" />
					</div>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="sa">Shop Address *</label>
						<input id="sa" bind:value={form.shop_address} required class="input-field mt-1" />
					</div>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="lst">Low-Stock Threshold (units) *</label>
						<input id="lst" type="number" min="0" bind:value={form.low_stock_threshold} required class="input-field mt-1" />
					</div>
					<div>
						<span class="block text-sm font-medium text-stone-700">Review Moderation *</span>
						<div class="mt-2 flex gap-4 text-sm">
							<label class="flex items-center gap-1.5">
								<input type="radio" bind:group={form.review_moderation} value="manual" /> Manual approval
							</label>
							<label class="flex items-center gap-1.5">
								<input type="radio" bind:group={form.review_moderation} value="automatic" /> Automatic publish
							</label>
						</div>
					</div>
				</div>
			</section>

			<section class="card space-y-4 p-6">
				<h2 class="text-base font-bold text-stone-900">Payment Settings</h2>
				<div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
					<div>
						<label class="block text-sm font-medium text-stone-700" for="pp">Payment Provider *</label>
						<select id="pp" bind:value={form.payment_provider} class="input-field mt-1">
							<option value="manual">Manual (Owner-verified transfer & COD)</option>
						</select>
					</div>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="ptl">Bank Transfer Time Limit (hours) *</label>
						<input id="ptl" type="number" min="1" bind:value={form.payment_time_limit_hours} required class="input-field mt-1" />
					</div>
					<div class="sm:col-span-2 flex flex-wrap gap-6 text-sm">
						<label class="flex items-center gap-2">
							<input type="checkbox" bind:checked={form.bank_transfer_enabled} /> Enable Bank Transfer
						</label>
						<label class="flex items-center gap-2">
							<input type="checkbox" bind:checked={form.cod_enabled} /> Enable Cash on Delivery (COD)
						</label>
					</div>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="bn">Bank Name</label>
						<input id="bn" bind:value={form.bank_name} class="input-field mt-1" />
					</div>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="ban">Bank Account Number</label>
						<input id="ban" bind:value={form.bank_account_number} class="input-field mt-1" />
					</div>
					<div class="sm:col-span-2">
						<label class="block text-sm font-medium text-stone-700" for="bah">Bank Account Holder</label>
						<input id="bah" bind:value={form.bank_account_holder} class="input-field mt-1" />
					</div>
				</div>
			</section>

			<section class="card space-y-4 p-6">
				<h2 class="text-base font-bold text-stone-900">Shipping Settings</h2>
				<div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
					<div>
						<label class="block text-sm font-medium text-stone-700" for="shp">Shipping Provider *</label>
						<select id="shp" bind:value={form.shipping_provider} class="input-field mt-1">
							<option value="manual">Manual (Owner enters carrier & tracking code)</option>
							<option value="ghn_api">GHN Carrier API (Prototype Stub)</option>
							<option value="ghtk_api">GHTK Carrier API (Prototype Stub)</option>
						</select>
					</div>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="shf">Shipping Fee (VND) *</label>
						<input id="shf" type="number" min="0" bind:value={form.shipping_fee} required class="input-field mt-1" />
					</div>
				</div>
			</section>

			<section class="card space-y-4 p-6">
				<h2 class="text-base font-bold text-stone-900">Policies</h2>
				<div>
					<label class="block text-sm font-medium text-stone-700" for="priv">Privacy Policy *</label>
					<textarea id="priv" rows="3" bind:value={form.privacy_policy} required class="input-field mt-1"></textarea>
				</div>
				<div>
					<label class="block text-sm font-medium text-stone-700" for="ret">Return Policy *</label>
					<textarea id="ret" rows="3" bind:value={form.return_policy} required class="input-field mt-1"></textarea>
				</div>
			</section>

			{#if errorMsg}<div class="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">{errorMsg}</div>{/if}
			{#if successMsg}<div class="rounded-lg bg-emerald-50 px-4 py-3 text-sm text-emerald-700">{successMsg}</div>{/if}

			<div class="flex gap-3">
				<button type="submit" disabled={saving} class="btn-primary">
					{saving ? 'Saving...' : 'Save Shop Settings'}
				</button>
				<button type="button" on:click={loadSettings} class="btn-secondary">Cancel</button>
			</div>
		</form>
	{/if}
</div>
