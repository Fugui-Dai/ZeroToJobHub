package com.example.demo.service;

import com.example.demo.common.BizException;
import com.example.demo.common.ErrorCode;
import com.example.demo.dto.BookCreateDTO;
import com.example.demo.entity.BookEntity;
import com.example.demo.vo.BookVO;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;

/**
 * 业务层示例：演示无状态单例规范（线程安全数据结构 + 显式参数校验 + Entity -> VO 转换）。
 * 学到第 14 课后，把 store 替换成 MyBatis-Plus Mapper 即可接入真实 MySQL！
 */
@Service
public class BookService {

    private static final Logger log = LoggerFactory.getLogger(BookService.class);

    private final AtomicLong idGenerator = new AtomicLong(1000L);
    private final Map<Long, BookEntity> store = new ConcurrentHashMap<>();

    public BookService() {
        long firstId = idGenerator.incrementAndGet();
        store.put(firstId, new BookEntity(
                firstId,
                "Spring Boot 入门与实战",
                "教程示例",
                5900L,
                "internal-seed-record",
                LocalDateTime.now()
        ));
    }

    public List<BookVO> list(String keyword) {
        String normalized = keyword == null ? "" : keyword.trim().toLowerCase();
        return store.values().stream()
                .filter(b -> normalized.isEmpty()
                        || b.title().toLowerCase().contains(normalized)
                        || b.author().toLowerCase().contains(normalized))
                .sorted(Comparator.comparingLong(BookEntity::id))
                .map(BookVO::from)
                .toList();
    }

    public BookVO getById(Long id) {
        BookEntity entity = store.get(id);
        if (entity == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "图书不存在, id=" + id);
        }
        return BookVO.from(entity);
    }

    public BookVO create(BookCreateDTO dto) {
        if (dto == null || dto.title() == null || dto.title().isBlank()) {
            throw new BizException(ErrorCode.BAD_REQUEST, "书名不能为空");
        }
        if (dto.author() == null || dto.author().isBlank()) {
            throw new BizException(ErrorCode.BAD_REQUEST, "作者不能为空");
        }
        if (dto.priceCent() == null || dto.priceCent() <= 0) {
            throw new BizException(ErrorCode.BAD_REQUEST, "价格必须大于 0（单位：分）");
        }

        long id = idGenerator.incrementAndGet();
        BookEntity entity = new BookEntity(
                id,
                dto.title().trim(),
                dto.author().trim(),
                dto.priceCent(),
                "created-via-api",
                LocalDateTime.now()
        );
        store.put(id, entity);
        log.info("创建图书成功, id={}, title={}", id, entity.title());
        return BookVO.from(entity);
    }

    public void delete(Long id) {
        BookEntity removed = store.remove(id);
        if (removed == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "要删除的图书不存在, id=" + id);
        }
        log.info("删除图书成功, id={}", id);
    }
}
