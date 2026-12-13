<script lang="ts">
	import { onMount } from 'svelte';
	import { ApiError, apiFetch } from '$lib/api';

	let fullName = '';
	let email = '';
	let phone = '';
	let currentPassword = '';
	let newPassword = '';
	let confirmNewPassword = '';
	let loading = true;
	let saving = false;
	let errorMsg = '';
	let successMsg = '';

	onMount(async () => {
		try {
			const res = await apiFetch('/api/admin/account');
			fullName = res.user.full_name;
			email = res.user.email;
			phone = res.user.phone || '';
		} finally {
			loading = false;
		}
	});

	async function handleSave() {
		errorMsg = '';
		successMsg = '';
		const wantsPasswordChange = currentPassword || newPassword || confirmNewPassword;
		if (wantsPasswordChange) {
			if (!currentPassword || !newPassword || !confirmNewPassword) {
				errorMsg = 'Please fill all three password fields to change your password.';
				return;
			}
			if (newPassword !== confirmNewPassword) {
				errorMsg = 'New passwords do not match.';
				return;
			}
		}

		saving = true;
		try {
			await apiFetch('/api/admin/account/profile', {
				method: 'PUT',
				body: JSON.stringify({ full_name: fullName.trim(), email: email.trim(), phone: phone.trim() })
			});
			if (wantsPasswordChange) {
				await apiFetch('/api/admin/account/password', {
					method: 'PUT',
					body: JSON.stringify({
						current_password: currentPassword,
						new_password: newPassword,
						confirm_new_password: confirmNewPassword
					})
				});
				currentPassword = '';
				newPassword = '';
				confirmNewPassword = '';
			}
			successMsg = 'Owner account updated successfully.';
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Unable to save changes.';
		} finally {
			saving = false;
		}
	}
</script>

<div class="mx-auto max-w-3xl space-y-6">
	<h1 class="text-2xl font-bold text-stone-900">Owner Account (A3)</h1>

	{#if loading}
		<div class="py-10 text-center text-sm text-stone-500">Loading...</div>
	{:else}
		<form on:submit|preventDefault={handleSave} class="card space-y-6 p-6">
			<div class="grid grid-cols-1 gap-6 md:grid-cols-2">
				<div class="space-y-4">
					<h2 class="font-bold text-stone-900">Profile</h2>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="ofn">Full Name *</label>
						<input id="ofn" bind:value={fullName} required class="input-field mt-1" />
					</div>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="oem">Email (login) *</label>
						<input id="oem" type="email" bind:value={email} required class="input-field mt-1" />
					</div>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="oph">Phone *</label>
						<input id="oph" bind:value={phone} required class="input-field mt-1" />
					</div>
				</div>

				<div class="space-y-4">
					<h2 class="font-bold text-stone-900">Change Password (Optional)</h2>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="ocp">Current Password</label>
						<input id="ocp" type="password" bind:value={currentPassword} class="input-field mt-1" />
					</div>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="onp">New Password</label>
						<input id="onp" type="password" bind:value={newPassword} class="input-field mt-1" />
					</div>
					<div>
						<label class="block text-sm font-medium text-stone-700" for="ocnp">Confirm New Password</label>
						<input id="ocnp" type="password" bind:value={confirmNewPassword} class="input-field mt-1" />
					</div>
				</div>
			</div>

			{#if errorMsg}<div class="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">{errorMsg}</div>{/if}
			{#if successMsg}<div class="rounded-lg bg-emerald-50 px-4 py-3 text-sm text-emerald-700">{successMsg}</div>{/if}

			<button type="submit" disabled={saving} class="btn-primary">
				{saving ? 'Saving...' : 'Save Changes'}
			</button>
		</form>
	{/if}
</div>
