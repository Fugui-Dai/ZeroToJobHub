// HttpClient.ts —— 可直接用于商业小游戏的基础 HTTP 封装
export class HttpClient {
    private static baseUrl: string = 'https://api.yourgame.com';
    private static token: string = '';

    static setToken(token: string) {
        this.token = token;
    }

    static post<T = any>(path: string, body: any, timeoutMs: number = 8000): Promise<T> {
        return new Promise((resolve, reject) => {
            const xhr = new XMLHttpRequest();
            xhr.open('POST', this.baseUrl + path, true);
            xhr.timeout = timeoutMs;
            xhr.setRequestHeader('Content-Type', 'application/json');

            // 如果已经登录拿到工牌，自动带上！
            if (this.token) {
                xhr.setRequestHeader('Authorization', 'Bearer ' + this.token);
            }

            xhr.onreadystatechange = () => {
                if (xhr.readyState !== 4) return;
                if (xhr.status >= 200 && xhr.status < 300) {
                    try {
                        resolve(JSON.parse(xhr.responseText) as T);
                    } catch (e) {
                        reject(new Error('服务器返回的 JSON 解析失败'));
                    }
                } else {
                    reject(new Error(`请求失败，状态码：${xhr.status}`));
                }
            };

            xhr.onerror = () => reject(new Error('网络错误，请检查网络连接'));
            xhr.ontimeout = () => reject(new Error('请求超时，请重试'));

            xhr.send(JSON.stringify(body));
        });
    }
}
