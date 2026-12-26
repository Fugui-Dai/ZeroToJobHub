// 仅限压测你自己启动的本地/测试环境！绝不未经允许压测他人或公网网站！
// 运行方式（需先起 02_web_compose）：
//   docker run --rm -i grafana/k6 run - < loadtest.js
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  vus: 10,
  duration: '20s',
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<300'],
  },
};

export default function () {
  const res = http.get('http://host.docker.internal:8080/health');
  check(res, {
    'status is 200': (r) => r.status === 200,
  });
  sleep(0.2);
}
