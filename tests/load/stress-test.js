import http from 'k6/http';
import { check, sleep } from 'k6';

const target = (__ENV.TARGET_URL || 'http://localhost:8000').replace(/\/$/, '');

export const options = {
  stages: [
    { duration: '1m', target: 25 },
    { duration: '2m', target: 100 },
    { duration: '1m', target: 100 },
    { duration: '1m', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.01'],
  },
};

export default function () {
  const response = http.get(`${target}/health`);
  check(response, { 'health responds with 200': (res) => res.status === 200 });
  sleep(1);
}
