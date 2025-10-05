"""
阿里云 OSS 服务
使用 alibabacloud-oss-v2 SDK
"""
import alibabacloud_oss_v2 as oss
from datetime import datetime
import hashlib
from app.core.config import settings
from app.core.logger import logger
from typing import Optional


class OSSService:
    """阿里云 OSS 服务类"""

    def __init__(self):
        """初始化 OSS 客户端"""
        if not all([
            settings.ALIYUN_OSS_ACCESSKEYID,
            settings.ALIYUN_OSS_ACCESSKEYSECRET,
            settings.ALIYUN_OSS_BUCKET,
            settings.ALIYUN_OSS_REGION
        ]):
            logger.warning("OSS 配置不完整，OSS 服务将不可用")
            self.client = None
            return

        try:
            # 创建配置（直接传入 access_key_id 和 access_key_secret）
            cfg = oss.config.Config(
                credentials_provider=oss.credentials.StaticCredentialsProvider(
                    access_key_id=settings.ALIYUN_OSS_ACCESSKEYID,
                    access_key_secret=settings.ALIYUN_OSS_ACCESSKEYSECRET
                ),
                region=settings.ALIYUN_OSS_REGION,
            )

            # 创建 OSS 客户端
            self.client = oss.Client(cfg)
            self.bucket = settings.ALIYUN_OSS_BUCKET
            self.folder = settings.ALIYUN_OSS_FOLDER
            self.cdn_domain = settings.ALIYUN_OSS_CDNDOMAIN or settings.ALIYUN_OSS_DOMAIN
            self.use_ssl = settings.ALIYUN_OSS_SSL

            logger.info(f"OSS 服务初始化成功 - Bucket: {self.bucket}, Region: {settings.ALIYUN_OSS_REGION}")

        except Exception as e:
            logger.error(f"OSS 服务初始化失败: {e}", exc_info=True)
            self.client = None

    async def upload_voice(
        self,
        audio_bytes: bytes,
        user_id: str = "default",
        file_extension: str = "mp3"
    ) -> Optional[str]:
        """
        上传语音文件到 OSS

        Args:
            audio_bytes: 音频文件字节
            user_id: 用户 ID
            file_extension: 文件扩展名（mp3, wav 等）

        Returns:
            访问 URL，失败返回 None
        """
        if not self.client:
            logger.error("OSS 客户端未初始化")
            return None

        try:
            # 生成唯一文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            hash_key = hashlib.md5(audio_bytes).hexdigest()[:8]

            # 构建文件路径
            if self.folder:
                object_key = f"{self.folder}/voice/{user_id}/{timestamp}_{hash_key}.{file_extension}"
            else:
                object_key = f"voice/{user_id}/{timestamp}_{hash_key}.{file_extension}"

            logger.info(f"开始上传语音文件: {object_key}, 大小: {len(audio_bytes)} bytes")

            # 上传文件
            request = oss.PutObjectRequest(
                bucket=self.bucket,
                key=object_key,
                body=audio_bytes
            )

            result = self.client.put_object(request)

            logger.info(f"OSS 上传响应: status_code={result.status_code}")

            if result.status_code == 200:
                # 生成访问 URL
                if self.cdn_domain:
                    # 使用 CDN 域名
                    protocol = "https" if self.use_ssl else "http"
                    url = f"{protocol}://{self.cdn_domain}/{object_key}"
                else:
                    # 使用 OSS 默认域名
                    protocol = "https" if self.use_ssl else "http"
                    url = f"{protocol}://{self.bucket}.{settings.ALIYUN_OSS_ENDPOINT}/{object_key}"

                logger.info(f"语音文件上传成功: {object_key} -> {url}")
                return url
            else:
                logger.error(f"语音文件上传失败: status_code={result.status_code}")
                return None

        except Exception as e:
            logger.error(f"语音文件上传异常: {e}", exc_info=True)
            return None

    async def delete_voice(self, object_key: str) -> bool:
        """
        删除语音文件

        Args:
            object_key: OSS 对象键

        Returns:
            是否删除成功
        """
        if not self.client:
            logger.error("OSS 客户端未初始化")
            return False

        try:
            request = oss.DeleteObjectRequest(
                bucket=self.bucket,
                key=object_key
            )

            result = self.client.delete_object(request)

            if result.status_code == 204:
                logger.info(f"语音文件删除成功: {object_key}")
                return True
            else:
                logger.error(f"语音文件删除失败: status_code={result.status_code}")
                return False

        except Exception as e:
            logger.error(f"语音文件删除异常: {e}", exc_info=True)
            return False


# 全局 OSS 服务实例
oss_service = OSSService()
