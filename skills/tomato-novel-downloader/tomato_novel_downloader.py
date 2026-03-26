#!/usr/bin/env python3
"""
番茄小说下载器 - Cursor Skill 实现
通过 Tomato-Novel-Downloader Web UI API 下载小说
自动检测并启动服务器
"""

import re
import os
import sys
import time
import json
import socket
import http.client
import subprocess
from pathlib import Path
from typing import Optional


class ServerManager:
    """管理 Tomato-Novel-Downloader 服务器"""

    # 可能的安装路径（按优先级排序）
    POSSIBLE_PATHS = [
        # 用户家目录下的标准安装位置
        Path.home() / "tomato-novel-downloader/TomatoNovelDownloader-macOS_arm64",
        Path.home() / "tomato-novel-downloader/TomatoNovelDownloader",
        Path.home() / "Downloads/tomato-novel-downloader/TomatoNovelDownloader-macOS_arm64",
        Path.home() / "Downloads/tomato-novel-downloader/TomatoNovelDownloader",
    ]

    def __init__(self, host: str = "127.0.0.1", port: int = 18423):
        self.host = host
        self.port = port
        self.process: Optional[subprocess.Popen] = None
        self.binary_path: Optional[Path] = None

    def is_running(self) -> bool:
        """检查服务器是否正在运行"""
        try:
            conn = http.client.HTTPConnection(self.host, self.port, timeout=2)
            conn.request("GET", "/")
            conn.close()
            return True
        except:
            return False

    def find_binary(self) -> Optional[Path]:
        """查找 Tomato-Novel-Downloader 二进制文件"""
        # 1. 检查已知路径（支持带版本号的文件名）
        for base_path in self.POSSIBLE_PATHS:
            if not base_path.parent.exists():
                continue
            # 查找目录中匹配的文件（支持版本号）
            for pattern in ["TomatoNovelDownloader-macOS_arm64*", "TomatoNovelDownloader*"]:
                for path in base_path.parent.glob(pattern):
                    if path.is_file() and not path.name.endswith('.txt') and not path.name.endswith('.yml'):
                        return path

        # 2. 搜索 PATH 中的可执行文件
        for cmd in ["TomatoNovelDownloader-macOS_arm64", "TomatoNovelDownloader"]:
            try:
                result = subprocess.run(
                    ["which", cmd],
                    capture_output=True,
                    text=True,
                    timeout=2
                )
                if result.returncode == 0:
                    path = Path(result.stdout.strip())
                    if path.exists():
                        return path
            except:
                pass

        # 3. 全局搜索（较慢，作为最后手段）
        search_dirs = [
            Path.home(),
            Path("/opt"),
        ]

        for search_dir in search_dirs:
            if not search_dir.exists():
                continue
            try:
                for pattern in ["**/TomatoNovelDownloader*", "**/tomato*downloader/**/*"]:
                    for path in search_dir.glob(pattern):
                        if path.is_file() and path.stat().st_size > 1000000:  # > 1MB
                            return path
            except PermissionError:
                continue

        return None

    def start_server(self, binary_path: Path) -> bool:
        """启动服务器"""
        try:
            # 使用绝对路径
            binary_path = binary_path.resolve()
            print(f"启动服务器: {binary_path}")

            # 切换到二进制文件所在目录
            work_dir = binary_path.parent

            # 确保目录存在
            if not work_dir.exists():
                print(f"✗ 工作目录不存在: {work_dir}")
                return False

            # 确保二进制文件可执行
            if not os.access(binary_path, os.X_OK):
                print(f"添加执行权限: {binary_path}")
                os.chmod(binary_path, 0o755)

            # 启动服务器（后台运行）
            self.process = subprocess.Popen(
                [str(binary_path), "--server"],
                cwd=str(work_dir),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True  # 防止随当前进程退出
            )

            # 等待服务器启动
            print("等待服务器就绪...")
            for i in range(30):  # 最多等待30秒
                time.sleep(1)
                if self.is_running():
                    print(f"✓ 服务器已启动 (PID: {self.process.pid})")
                    return True
                if self.process.poll() is not None:
                    # 进程已退出
                    print(f"✗ 服务器启动失败 (退出码: {self.process.returncode})")
                    return False

            print("✗ 服务器启动超时")
            return False

        except Exception as e:
            print(f"✗ 启动服务器失败: {e}")
            import traceback
            traceback.print_exc()
            return False

    def ensure_running(self) -> bool:
        """确保服务器在运行（检查/启动）"""
        # 1. 检查是否已在运行
        if self.is_running():
            print("✓ 服务器已在运行")
            return True

        print("⊘ 服务器未运行，尝试启动...")

        # 2. 查找二进制文件
        binary = self.find_binary()
        if not binary:
            print("✗ 找不到 Tomato-Novel-Downloader 二进制文件")
            print("\n请按以下步骤安装：")
            print("1. 打开终端")
            print("2. 创建目录：mkdir -p ~/tomato-novel-downloader")
            print("3. 运行一键安装脚本：")
            print("   bash <(curl -sL https://raw.githubusercontent.com/zhongbai2333/Tomato-Novel-Downloader/main/installer.sh)")
            print("4. 或者手动从 https://github.com/zhongbai2333/Tomato-Novel-Downloader/releases 下载")
            print("   将可执行文件放到 ~/tomato-novel-downloader/ 目录下")
            return False

        print(f"找到二进制文件: {binary}")
        self.binary_path = binary

        # 3. 启动服务器
        return self.start_server(binary)

    def stop(self):
        """停止服务器"""
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=5)
            except:
                self.process.kill()
            self.process = None


class TomatoNovelDownloader:
    """番茄小说下载客户端"""

    def __init__(self, host: str = "127.0.0.1", port: int = 18423):
        self.host = host
        self.port = port
        self.server_manager = ServerManager(host, port)

    def _http_request(self, method: str, path: str, data: dict = None, params: dict = None) -> dict:
        """发送 HTTP 请求（每次新建连接）"""
        conn = http.client.HTTPConnection(self.host, self.port, timeout=30)
        try:
            url = path
            if params:
                query = "&".join([f"{k}={v}" for k, v in params.items()])
                url = f"{path}?{query}"

            headers = {"Accept": "application/json"}
            body = None

            if method == "POST" and data:
                headers["Content-Type"] = "application/json"
                body = json.dumps(data)

            conn.request(method, url, body=body, headers=headers)
            resp = conn.getresponse()
            resp_body = resp.read().decode('utf-8')

            if resp.status >= 400:
                raise Exception(f"HTTP {resp.status}: {resp_body}")

            if not resp_body:
                return {}

            try:
                return json.loads(resp_body)
            except json.JSONDecodeError as e:
                raise Exception(f"JSON 解析失败: {e}, 响应内容: {resp_body[:200]}")
        finally:
            conn.close()

    def extract_book_id(self, url_or_id: str) -> str:
        """从 URL 提取 book_id"""
        if url_or_id.isdigit():
            return url_or_id

        patterns = [
            r'/page/(\d+)',
            r'/reader/(\d+)',
            r'book_id=(\d+)',
        ]

        for pattern in patterns:
            match = re.search(pattern, url_or_id)
            if match:
                return match.group(1)

        raise ValueError(f"无法从输入提取 book_id: {url_or_id}")

    def create_job(self, book_id: str) -> dict:
        """创建下载任务"""
        return self._http_request("POST", "/api/jobs", data={"book_id": book_id})

    def list_jobs(self) -> list:
        """获取所有任务列表"""
        resp = self._http_request("GET", "/api/jobs")
        return resp.get("items", [])

    def get_job_status(self, job_id: int) -> dict:
        """获取任务状态"""
        resp = self._http_request("GET", "/api/jobs", params={"id": job_id})
        if resp is None:
            raise Exception(f"查询任务 {job_id} 失败：服务器返回空响应")

        items = resp.get("items", []) if isinstance(resp, dict) else []
        if not items:
            raise Exception(f"任务 {job_id} 不存在")
        return items[0]

    def wait_for_completion(self, job_id: int, max_wait: int = 300) -> dict:
        """等待任务完成"""
        print(f"等待任务 {job_id} 完成...")

        start_time = time.time()
        while time.time() - start_time < max_wait:
            job = self.get_job_status(job_id)
            state = job.get("state", "Unknown")

            if state == "done":
                print(f"✓ 下载完成！")
                return job
            elif state == "failed":
                error = job.get("error", "未知错误")
                raise Exception(f"下载失败: {error}")
            elif state == "canceled":
                raise Exception("任务被取消")

            # 显示进度（处理 progress 可能为 None 的情况）
            progress = job.get("progress") or {}
            saved = progress.get("saved_chapters", 0) if progress else 0
            total = progress.get("chapter_total", 0) if progress else 0

            if total > 0:
                percent = (saved / total) * 100
                print(f"  进度: {saved}/{total} ({percent:.1f}%) - {state}")
            else:
                print(f"  状态: {state}")

            time.sleep(2)

        raise TimeoutError(f"等待超时 ({max_wait}秒)")

    def find_downloaded_file(self, book_name: str, base_dir: Path = None) -> Path:
        """查找下载的文件"""
        # 优先使用服务器管理的下载目录
        if self.server_manager.binary_path:
            default_base = self.server_manager.binary_path.parent
        else:
            default_base = Path.home() / "tomato-novel-downloader"

        if base_dir is None:
            base_dirs = [
                default_base,
                Path.home() / "tomato-novel-downloader",
            ]
        else:
            base_dirs = [base_dir]

        for base in base_dirs:
            if not base.exists():
                continue

            # 直接检查根目录
            for ext in ['.txt', '.epub']:
                path = base / f"{book_name}{ext}"
                if path.exists():
                    return path

            # 搜索目录中的所有文件
            for item in base.iterdir():
                if book_name in item.name and item.suffix in ['.txt', '.epub']:
                    return item

        raise FileNotFoundError(f"找不到下载的文件: {book_name}")

    def get_existing_job(self, book_id: str) -> dict:
        """查找已存在的完成任务"""
        try:
            jobs = self.list_jobs()
            for job in jobs:
                if job.get("book_id") == book_id and job.get("state") == "done":
                    return job
            return None
        except Exception:
            return None

    def epub_to_txt(self, epub_path: Path) -> str:
        """将 EPUB 转换为 TXT"""
        try:
            from ebooklib import epub
            from bs4 import BeautifulSoup
        except ImportError:
            print("安装依赖: ebooklib beautifulsoup4")
            import subprocess
            subprocess.run([sys.executable, "-m", "pip", "install", "ebooklib", "beautifulsoup4", "-q"])
            from ebooklib import epub
            from bs4 import BeautifulSoup

        book = epub.read_epub(str(epub_path))
        chapters = []

        for item in book.get_items():
            if isinstance(item, epub.EpubHtml):
                soup = BeautifulSoup(item.get_content(), 'html.parser')

                # 获取标题
                title = soup.find('h1') or soup.find('h2')
                title_text = title.get_text(strip=True) if title else ""

                # 获取正文
                paragraphs = []
                for p in soup.find_all(['p', 'div']):
                    text = p.get_text(strip=True)
                    if len(text) > 5:
                        paragraphs.append(text)

                if paragraphs:
                    if title_text:
                        chapters.append(f"\n{'='*60}\n{title_text}\n{'='*60}\n")
                    chapters.append('\n\n'.join(paragraphs))
                    chapters.append('\n')

        return '\n'.join(chapters)

    def download_novel(self, url_or_id: str, max_wait: int = 300) -> str:
        """
        下载小说并返回 TXT 内容
        自动检测并启动服务器

        Args:
            url_or_id: 番茄小说 URL 或 book_id
            max_wait: 最大等待时间（秒）

        Returns:
            小说文本内容
        """
        # 0. 确保服务器在运行
        print("=" * 60)
        print("番茄小说下载器")
        print("=" * 60)

        if not self.server_manager.ensure_running():
            raise Exception("无法启动 Tomato-Novel-Downloader 服务器")

        print("-" * 60)

        # 1. 提取 book_id
        book_id = self.extract_book_id(url_or_id)
        print(f"Book ID: {book_id}")

        # 2. 首先检查是否已有完成的下载
        print(f"检查是否已有完成的下载...")
        existing_job = self.get_existing_job(book_id)

        if existing_job:
            print(f"✓ 找到已完成的任务！")
            completed_job = existing_job
        else:
            # 3. 创建新任务
            print(f"创建下载任务...")
            try:
                job = self.create_job(book_id)
                job_id = job["id"]
                print(f"✓ 任务创建成功: {job_id}")

                # 4. 等待完成
                completed_job = self.wait_for_completion(job_id, max_wait)
            except Exception as e:
                error_str = str(e)
                if "429" in error_str:
                    print("服务器忙（429），等待现有任务完成...")
                    time.sleep(5)
                    existing_job = self.get_existing_job(book_id)
                    if existing_job:
                        print(f"✓ 找到已完成的任务！")
                        completed_job = existing_job
                    else:
                        raise Exception("服务器忙，请稍后重试")
                else:
                    raise

        # 5. 获取书名
        book_name = completed_job.get("title", book_id)
        if not book_name or book_name == book_id:
            book_name = completed_job.get("book_id", book_id)

        print(f"书名: {book_name}")

        # 6. 查找文件
        print(f"查找下载的文件...")
        file_path = self.find_downloaded_file(book_name)
        print(f"✓ 找到文件: {file_path}")

        # 7. 读取内容
        if file_path.suffix.lower() == '.txt':
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        elif file_path.suffix.lower() == '.epub':
            print(f"转换 EPUB 到 TXT...")
            content = self.epub_to_txt(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {file_path.suffix}")

        print(f"✓ 读取完成: {len(content)} 字符")
        return content


def download_tomato_novel(url_or_id: str, output_path: str = None) -> tuple[str, str]:
    """
    下载番茄小说并保存为 TXT
    自动检测并启动服务器

    Args:
        url_or_id: 番茄小说 URL 或 book_id
        output_path: 输出文件路径（可选，默认保存到服务器目录)

    Returns:
        (小说文本内容, TXT文件完整路径)
    """
    downloader = TomatoNovelDownloader()

    # 下载小说
    content = downloader.download_novel(url_or_id)

    # 保存到文件
    if output_path is None:
        # 默认保存到服务器所在目录的 novels/ 文件夹
        if downloader.server_manager.binary_path:
            base_dir = downloader.server_manager.binary_path.parent
        else:
            base_dir = Path.home() / "tomato-novel-downloader"
        book_id = downloader.extract_book_id(url_or_id)
        output_path = base_dir / "novels" / f"{book_id}.txt"

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)

    # 输出完整路径（使用绝对路径）
    abs_path = output_file.resolve()
    print(f"\n{'='*60}")
    print(f"✓ 下载完成！")
    print(f"✓ 文件保存位置: {abs_path}")
    print(f"✓ 总字符数: {len(content)}")
    print(f"{'='*60}")

    return content, str(abs_path)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python tomato_novel_downloader.py <番茄小说URL或book_id>")
        print("Example: python tomato_novel_downloader.py https://fanqienovel.com/page/7585469751904717848")
        sys.exit(1)

    url_or_id = sys.argv[1]
    try:
        content, file_path = download_tomato_novel(url_or_id)
        # 命令行模式下也输出路径信息
        print(f"\n文件路径: {file_path}")
    except Exception as e:
        print(f"\n✗ 错误: {e}")
        sys.exit(1)
