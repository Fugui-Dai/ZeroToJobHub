#include <stdio.h>
#include <stdlib.h>

typedef struct TNode {
    int val;
    struct TNode *left;
    struct TNode *right;
} TNode;

static TNode *tnode_new(int val) {
    TNode *n = calloc(1, sizeof(TNode));
    if (n != NULL) {
        n->val = val;
    }
    return n;
}

static void preorder(const TNode *r) {
    if (r == NULL) {
        return;
    }
    printf("%d ", r->val);
    preorder(r->left);
    preorder(r->right);
}

static void inorder(const TNode *r) {
    if (r == NULL) {
        return;
    }
    inorder(r->left);
    printf("%d ", r->val);
    inorder(r->right);
}

static void postorder(const TNode *r) {
    if (r == NULL) {
        return;
    }
    postorder(r->left);
    postorder(r->right);
    printf("%d ", r->val);
}

static void levelorder(TNode *root) {
    if (root == NULL) {
        return;
    }
    TNode *q[64];
    int head = 0;
    int tail = 0;
    q[tail++] = root;
    while (head < tail) {
        TNode *cur = q[head++];
        printf("%d ", cur->val);
        if (cur->left != NULL && tail < 64) {
            q[tail++] = cur->left;
        }
        if (cur->right != NULL && tail < 64) {
            q[tail++] = cur->right;
        }
    }
}

/* 必须后序释放：先释放孩子，再释放父节点 */
static void tree_free(TNode *r) {
    if (r == NULL) {
        return;
    }
    tree_free(r->left);
    tree_free(r->right);
    free(r);
}

int main(void) {
    TNode *root = tnode_new(1);
    if (root == NULL) {
        return 1;
    }
    root->left = tnode_new(2);
    root->right = tnode_new(3);
    if (root->left == NULL || root->right == NULL) {
        tree_free(root);
        return 1;
    }
    root->left->left = tnode_new(4);
    root->left->right = tnode_new(5);

    printf("前序: "); preorder(root);   printf("\n");
    printf("中序: "); inorder(root);    printf("\n");
    printf("后序: "); postorder(root);  printf("\n");
    printf("层序: "); levelorder(root); printf("\n");

    tree_free(root);
    return 0;
}
