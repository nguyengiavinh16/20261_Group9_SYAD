<script lang="ts">
	import { onMount } from 'svelte';
	import { ApiError, apiFetch } from '$lib/api';

	let provider = 'console';
	let credentials = '';
	let senderName = '';
	let senderEmail = '';
	let hasCredentials = false;
	let loading = true;
	let saving = false;
	let errorMsg = '';
	let successMsg = '';

	async function loadSettings() {
		loading = true;
		try {
			const res = await apiFetch('/api/admin/settings/notifications');
			const s = res.settings;
			provider = s.provider;
			hasCredentials = s.has_credentials;
			senderName = s.sender_name;
			senderEmail = s.sender_email;
			credentials = '';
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
			const res = await apiFetch('/api/admin/settings/notifications', {
				method: 'PUT',
				body: JSON.stringify({
					provider,
					credentials: credentials.trim(),
					sender_name: senderName.trim(),
					sender_email: senderEmail.trim()
				})
			});
			successMsg = res.message || 'Test email accepted and notification settings saved.';
			hasCredentials = true;
			credentials = '';
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Test email failed; previous settings were retained.';
		} finally {
			saving = false;
		}
	}
</script>

<div class="mx-auto max-w-2xl space-y-6">
	<div>
		<h1 class="text-2xl font-bold text-stone-900">Notification Settings (A2)</h1>
		<p class="mt-1 text-sm text-stone-600">
			Configure the email service used for order updates and password reset links. Saving sends a test email to the administrator first.
		</p>
	</div>

	{#if loading}
		<div class="py-10 text-center text-sm text-stone-500">Loading...</div>
	{:else}
		<form on:submit|preventDefault={handleSave} class="card space-y-4 p-6">
			<div>
				<label class="block text-sm font-medium text-stone-700" for="np">Email Provider *</label>
				<select id="np" bind:value={provider} class="input-field mt-1">
					<option value="console">Console / Local Prototype Sender</option>
					<option value="gmail_smtp">Gmail SMTP</option>
					<option value="sendgrid">SendGrid API</option>
				</select>
			</div>

			<div>
				<label class="block text-sm font-medium text-stone-700" for="nc">
					Credentials / API Key * {hasCredentials ? '(stored encrypted; never shown back — re-enter to update)' : ''}
				</label>
				<input
					id="nc"
					type="password"
					bind:value={credentials}
					required
					placeholder="Enter SMTP app password or API key (use INVALID to test failure)"
					class="input-field mt-1"
				/>
			</div>

			<div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
				<div>
					<label class="block text-sm font-medium text-stone-700" for="nsn">Sender Name *</label>
					<input id="nsn" bind:value={senderName} required class="input-field mt-1" />
				</div>
				<div>
					<label class="block text-sm font-medium text-stone-700" for="nse">Sender Email *</label>
					<input id="nse" type="email" bind:value={senderEmail} required class="input-field mt-1" />
				</div>
			</div>

			{#if errorMsg}
				<div class="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">{errorMsg}</div>
			{/if}
			{#if successMsg}
				<div class="rounded-lg bg-emerald-50 px-4 py-3 text-sm text-emerald-700">{successMsg}</div>
			{/if}

			<div class="flex gap-3">
				<button type="submit" disabled={saving || !credentials.trim()} class="btn-primary">
					{saving ? 'Sending Test Email...' : 'Save & Send Test Email'}
				</button>
				<button type="button" on:click={loadSettings} class="btn-secondary">Cancel</button>
			</div>
		</form>
	{/if}
</div>
