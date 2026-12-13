import type { Handle } from '@sveltejs/kit';
import { env } from '$env/dynamic/private';

export const handle: Handle = async ({ event, resolve }) => {
	const backendUrl = env.BACKEND_URL;
	if (
		backendUrl &&
		(event.url.pathname.startsWith('/api') || event.url.pathname.startsWith('/uploads'))
	) {
		const target = `${backendUrl}${event.url.pathname}${event.url.search}`;
		const headers = new Headers(event.request.headers);
		headers.delete('host');
		const resp = await fetch(target, {
			method: event.request.method,
			headers,
			body:
				event.request.method === 'GET' || event.request.method === 'HEAD'
					? undefined
					: await event.request.arrayBuffer()
		});
		return new Response(resp.body, {
			status: resp.status,
			statusText: resp.statusText,
			headers: resp.headers
		});
	}
	return resolve(event);
};
