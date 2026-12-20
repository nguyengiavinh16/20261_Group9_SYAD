export class ApiError extends Error {
	status: number;
	errors: string[];

	constructor(status: number, message: string, errors: string[] = []) {
		super(message);
		this.status = status;
		this.errors = errors;
	}
}

export async function apiFetch<T = any>(path: string, init: RequestInit = {}): Promise<T> {
	const headers = new Headers(init.headers);
	if (init.body && !(init.body instanceof FormData) && !headers.has('Content-Type')) {
		headers.set('Content-Type', 'application/json');
	}

	const res = await fetch(path, {
		...init,
		headers,
		credentials: 'include'
	});

	const text = await res.text();
	let data: any = {};
	try {
		data = text ? JSON.parse(text) : {};
	} catch {
		data = { detail: text || 'Unexpected server response' };
	}

	if (!res.ok) {
		let message = 'Request failed';
		let errors: string[] = [];
		if (typeof data.detail === 'string') {
			message = data.detail;
			errors = [data.detail];
		} else if (Array.isArray(data.detail)) {
			errors = data.detail.map((d: any) =>
				typeof d === 'string' ? d : `${(d.loc || []).slice(1).join('.')}: ${d.msg}`
			);
			message = errors.join('; ');
		}
		throw new ApiError(res.status, message, errors);
	}

	return data as T;
}

export function formatVnd(amount: number | null | undefined): string {
	const n = Number(amount ?? 0);
	return `${n.toLocaleString('en-US')} VND`;
}

export function formatDateTime(iso: string | null | undefined): string {
	if (!iso) return '—';
	return new Date(iso).toLocaleString('en-US');
}

export function formatDate(iso: string | null | undefined): string {
	if (!iso) return '—';
	return new Date(iso).toLocaleDateString('en-US');
}

export function formatSelectedOptions(
	options: Array<{ option_name: string; value: string }> | undefined
): string {
	if (!options || options.length === 0) return '';
	return options.map((o) => `${o.option_name}: ${o.value}`).join(', ');
}
