import json
import os
import re
import shutil
import subprocess
import tempfile

SCRATCH_DIR = os.path.dirname(os.path.abspath(__file__))
LC_ALL_PATH = os.path.join(SCRATCH_DIR, "lc_code_all.json")

with open(LC_ALL_PATH, "r", encoding="utf-8") as f:
    code_map = json.load(f)

# Fix 4 overflow-prone expressions
code_map["23"] = code_map["23"].replace(
    "(a, b) -> a.val - b.val",
    "(a, b) -> Integer.compare(a.val, b.val)",
)
code_map["4"] = code_map["4"].replace(
    "int i = (l + r) / 2,",
    "int i = l + (r - l) / 2,",
)
code_map["743"] = code_map["743"].replace(
    "(a, b) -> a[1] - b[1]",
    "(a, b) -> Integer.compare(a[1], b[1])",
)
code_map["347"] = code_map["347"].replace(
    "(a, b) -> cnt.get(a) - cnt.get(b)",
    "(a, b) -> Integer.compare(cnt.get(a), cnt.get(b))",
)

# Also update lc_code_1..3? Not needed if we read lc_code_all.json everywhere, save cleanly:
with open(LC_ALL_PATH, "w", encoding="utf-8") as f:
    json.dump(code_map, f, ensure_ascii=False, indent=2)

# Build ONE single javac compilation + runtime execution covering ALL 150 problems!
tmp = tempfile.mkdtemp(prefix="lc_run150_")
try:
    sdir = os.path.join(tmp, "lc_stubs")
    os.makedirs(sdir)
    stubs = {
        "ListNode.java": """package lc_stubs;
public class ListNode {
    public int val; public ListNode next;
    public ListNode() {}
    public ListNode(int val) { this.val = val; }
    public ListNode(int val, ListNode next) { this.val = val; this.next = next; }
}""",
        "TreeNode.java": """package lc_stubs;
public class TreeNode {
    public int val; public TreeNode left; public TreeNode right;
    public TreeNode() {}
    public TreeNode(int val) { this.val = val; }
    public TreeNode(int val, TreeNode left, TreeNode right) { this.val = val; this.left = left; this.right = right; }
}""",
        "Node.java": """package lc_stubs;
public class Node {
    public int val; public Node next; public Node random;
    public Node(int val) { this.val = val; }
}""",
        "VersionControl.java": """package lc_stubs;
public class VersionControl {
    public static int BAD = 4;
    public boolean isBadVersion(int version) { return version >= BAD; }
}""",
    }
    java_files = []
    for fn, src in stubs.items():
        p = os.path.join(sdir, fn)
        with open(p, "w", encoding="utf-8") as f:
            f.write(src)
        java_files.append(p)

    # Write each of the 150 solutions into its own package p<id> with public class & methods
    for k, src in code_map.items():
        pid = int(k)
        pdir = os.path.join(tmp, f"p{pid}")
        os.makedirs(pdir)
        # Find class name
        m = re.search(r"(?:public\s+)?class\s+(\w+)", src)
        assert m, f"No class name in #{pid}"
        cname = m.group(1)
        # Make top-level class public so TestAll150 can instantiate it
        mod = re.sub(r"^(?:public\s+)?class\s+" + cname, f"public class {cname}", src, count=1, flags=re.M)
        full_src = f"package p{pid};\nimport java.util.*;\nimport lc_stubs.*;\n{mod}\n"
        fpath = os.path.join(pdir, f"{cname}.java")
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(full_src)
        java_files.append(fpath)

    # Comprehensive test runner hitting ALL 150 problems!
    runner = r'''
import java.util.*;
import lc_stubs.*;

public class TestAll150 {
    static int passed = 0;
    static List<String> testedIds = new ArrayList<>();

    static void ok(int id, boolean cond, String msg) {
        if (!cond) throw new AssertionError("FAIL #" + id + ": " + msg);
        if (!testedIds.contains(String.valueOf(id))) {
            testedIds.add(String.valueOf(id));
            passed++;
        }
    }

    static ListNode list(int... vals) {
        ListNode d = new ListNode(0), c = d;
        for (int v : vals) { c.next = new ListNode(v); c = c.next; }
        return d.next;
    }
    static int[] toArr(ListNode h) {
        List<Integer> r = new ArrayList<>();
        while (h != null) { r.add(h.val); h = h.next; }
        return r.stream().mapToInt(Integer::intValue).toArray();
    }
    static TreeNode tn(int v, TreeNode l, TreeNode r) { return new TreeNode(v, l, r); }
    static boolean eq(int[] a, int[] b) { return Arrays.equals(a, b); }

    public static void main(String[] args) {
        // Topic 1: Arrays & Hashing (14)
        ok(1, eq(new p1.Solution().twoSum(new int[]{2,7,11,15}, 9), new int[]{0,1}), "twoSum");
        ok(49, new p49.Solution().groupAnagrams(new String[]{"eat","tea","tan","ate","nat","bat"}).size() == 3, "groupAnagrams");
        ok(128, new p128.Solution().longestConsecutive(new int[]{100,4,200,1,3,2}) == 4 && new p128.Solution().longestConsecutive(new int[]{}) == 0, "longestConsecutive");
        ok(217, new p217.Solution().containsDuplicate(new int[]{1,2,3,1}) && !new p217.Solution().containsDuplicate(new int[]{1,2,3}), "containsDup");
        ok(242, new p242.Solution().isAnagram("anagram","nagaram") && !new p242.Solution().isAnagram("rat","car"), "isAnagram");
        ok(169, new p169.Solution().majorityElement(new int[]{2,2,1,1,1,2,2}) == 2, "majority");
        ok(560, new p560.Solution().subarraySum(new int[]{1,1,1}, 2) == 2 && new p560.Solution().subarraySum(new int[]{-1,-1,1}, 0) == 1, "subarraySum");
        ok(238, eq(new p238.Solution().productExceptSelf(new int[]{1,2,3,4}), new int[]{24,12,8,6}), "productExceptSelf");
        ok(41, new p41.Solution().firstMissingPositive(new int[]{3,4,-1,1}) == 2 && new p41.Solution().firstMissingPositive(new int[]{1,2,0}) == 3, "firstMissingPos");
        { int[] a = {1,2,3,4,5,6,7}; new p189.Solution().rotate(a, 3); ok(189, eq(a, new int[]{5,6,7,1,2,3,4}), "rotate"); }
        { int[][] m = {{1,2},{3,4}}; new p48.Solution().rotate(m); ok(48, eq(m[0], new int[]{3,1}) && eq(m[1], new int[]{4,2}), "rotateImg"); }
        ok(54, new p54.Solution().spiralOrder(new int[][]{{1,2,3},{4,5,6},{7,8,9}}).equals(Arrays.asList(1,2,3,6,9,8,7,4,5)), "spiral");
        { int[][] m = {{1,1,1},{1,0,1},{1,1,1}}; new p73.Solution().setZeroes(m); ok(73, m[1][0]==0 && m[0][1]==0 && m[0][0]==1, "setZeroes"); }
        ok(349, new p349.Solution().intersection(new int[]{1,2,2,1}, new int[]{2,2}).length == 1, "intersection");

        // Topic 2: Two Pointers (11)
        { int[] a = {0,1,0,3,12}; new p283.Solution().moveZeroes(a); ok(283, eq(a, new int[]{1,3,12,0,0}), "moveZeroes"); }
        ok(27, new p27.Solution().removeElement(new int[]{3,2,2,3}, 3) == 2, "removeElem");
        ok(26, new p26.Solution().removeDuplicates(new int[]{1,1,2}) == 2 && new p26.Solution().removeDuplicates(new int[]{}) == 0, "removeDup");
        { int[] a = {1,2,3,0,0,0}; new p88.Solution().merge(a, 3, new int[]{2,5,6}, 3); ok(88, eq(a, new int[]{1,2,2,3,5,6}), "merge"); }
        ok(125, new p125.Solution().isPalindrome("A man, a plan, a canal: Panama") && !new p125.Solution().isPalindrome("race a car"), "isPal");
        { char[] c = {'h','e','l','l','o'}; new p344.Solution().reverseString(c); ok(344, new String(c).equals("olleh"), "revStr"); }
        ok(167, eq(new p167.Solution().twoSum(new int[]{2,7,11,15}, 9), new int[]{1,2}), "twoSumII");
        ok(11, new p11.Solution().maxArea(new int[]{1,8,6,2,5,4,8,3,7}) == 49, "maxArea");
        ok(15, new p15.Solution().threeSum(new int[]{-1,0,1,2,-1,-4}).size() == 2, "threeSum");
        ok(16, new p16.Solution().threeSumClosest(new int[]{-1,2,1,-4}, 1) == 2, "threeSumClosest");
        ok(42, new p42.Solution().trap(new int[]{0,1,0,2,1,0,1,3,2,1,2,1}) == 6, "trap");

        // Topic 3: Sliding Window (10)
        ok(3, new p3.Solution().lengthOfLongestSubstring("abcabcbb") == 3 && new p3.Solution().lengthOfLongestSubstring("") == 0 && new p3.Solution().lengthOfLongestSubstring("abba") == 2, "longestSub");
        ok(209, new p209.Solution().minSubArrayLen(7, new int[]{2,3,1,2,4,3}) == 2 && new p209.Solution().minSubArrayLen(100, new int[]{1,2}) == 0, "minSubLen");
        ok(438, new p438.Solution().findAnagrams("cbaebabacd", "abc").equals(Arrays.asList(0,6)), "findAnagrams");
        ok(567, new p567.Solution().checkInclusion("ab", "eidbaooo") && !new p567.Solution().checkInclusion("ab", "eidboaoo"), "checkIncl");
        ok(76, new p76.Solution().minWindow("ADOBECODEBANC", "ABC").equals("BANC") && new p76.Solution().minWindow("a", "aa").equals(""), "minWin");
        ok(643, Math.abs(new p643.Solution().findMaxAverage(new int[]{1,12,-5,-6,50,3}, 4) - 12.75) < 1e-6, "maxAvg");
        ok(1004, new p1004.Solution().longestOnes(new int[]{1,1,1,0,0,0,1,1,1,1,0}, 2) == 6, "longestOnes");
        ok(904, new p904.Solution().totalFruit(new int[]{1,2,3,2,2}) == 4, "totalFruit");
        ok(1456, new p1456.Solution().maxVowels("abciiidef", 3) == 3, "maxVowels");
        ok(239, eq(new p239.Solution().maxSlidingWindow(new int[]{1,3,-1,-3,5,3,6,7}, 3), new int[]{3,3,5,5,6,7}), "maxWin");

        // Topic 4: Stack & Queue (12)
        ok(20, new p20.Solution().isValid("()[]{}") && !new p20.Solution().isValid("(]"), "isValid");
        { p155.MinStack ms = new p155.MinStack(); ms.push(-2); ms.push(0); ms.push(-3); int a=ms.getMin(); ms.pop(); ok(155, a==-3 && ms.getMin()==-2 && ms.top()==0, "MinStack"); }
        { p232.MyQueue q = new p232.MyQueue(); q.push(1); q.push(2); ok(232, q.peek()==1 && q.pop()==1 && !q.empty(), "MyQueue"); }
        { p225.MyStack st = new p225.MyStack(); st.push(1); st.push(2); ok(225, st.top()==2 && st.pop()==2 && !st.empty(), "MyStack"); }
        ok(150, new p150.Solution().evalRPN(new String[]{"2","1","+","3","*"}) == 9, "evalRPN");
        ok(394, new p394.Solution().decodeString("3[a2[c]]").equals("accaccacc"), "decodeStr");
        ok(739, eq(new p739.Solution().dailyTemperatures(new int[]{73,74,75,71,69,72,76,73}), new int[]{1,1,4,2,1,1,0,0}), "dailyTemp");
        ok(496, eq(new p496.Solution().nextGreaterElement(new int[]{4,1,2}, new int[]{1,3,4,2}), new int[]{-1,3,-1}), "nextGreater");
        ok(503, eq(new p503.Solution().nextGreaterElements(new int[]{1,2,1}), new int[]{2,-1,2}), "nextGreaterII");
        ok(84, new p84.Solution().largestRectangleArea(new int[]{2,1,5,6,2,3}) == 10, "largestRect");
        ok(71, new p71.Solution().simplifyPath("/a/./b/../../c/").equals("/c") && new p71.Solution().simplifyPath("/../").equals("/"), "simplifyPath");
        ok(1047, new p1047.Solution().removeDuplicates("abbaca").equals("ca"), "rmAdjDup");

        // Topic 5: Linked List (15)
        ok(206, eq(toArr(new p206.Solution().reverseList(list(1,2,3))), new int[]{3,2,1}) && new p206.Solution().reverseList(null)==null, "revList");
        ok(92, eq(toArr(new p92.Solution().reverseBetween(list(1,2,3,4,5), 2, 4)), new int[]{1,4,3,2,5}), "revBetween");
        ok(25, eq(toArr(new p25.Solution().reverseKGroup(list(1,2,3,4,5), 2)), new int[]{2,1,4,3,5}), "revKGroup");
        ok(21, eq(toArr(new p21.Solution().mergeTwoLists(list(1,2,4), list(1,3,4))), new int[]{1,1,2,3,4,4}), "mergeTwo");
        ok(23, eq(toArr(new p23.Solution().mergeKLists(new ListNode[]{list(Integer.MIN_VALUE, 5), list(Integer.MAX_VALUE)})), new int[]{Integer.MIN_VALUE,5,Integer.MAX_VALUE}), "mergeK_overflow");
        { ListNode a = list(1,2,3); a.next.next.next = a.next; ok(141, new p141.Solution().hasCycle(a) && !new p141.Solution().hasCycle(list(1,2)), "hasCycle"); }
        { ListNode a = list(3,2,0,-4); a.next.next.next.next = a.next; ok(142, new p142.Solution().detectCycle(a) == a.next && new p142.Solution().detectCycle(null)==null, "detectCycle"); }
        { ListNode sh = list(8,4); ListNode a = new ListNode(4, sh), b = new ListNode(5, new ListNode(6, sh)); ok(160, new p160.Solution().getIntersectionNode(a,b)==sh, "intersect"); }
        ok(876, new p876.Solution().middleNode(list(1,2,3,4,5)).val == 3, "midNode");
        ok(19, eq(toArr(new p19.Solution().removeNthFromEnd(list(1,2,3,4,5), 2)), new int[]{1,2,3,5}), "rmNth");
        ok(2, eq(toArr(new p2.Solution().addTwoNumbers(list(2,4,3), list(5,6,4))), new int[]{7,0,8}), "addTwo");
        ok(234, new p234.Solution().isPalindrome(list(1,2,2,1)) && !new p234.Solution().isPalindrome(list(1,2)), "palList");
        ok(148, eq(toArr(new p148.Solution().sortList(list(4,2,1,3))), new int[]{1,2,3,4}), "sortList");
        { ListNode h = list(1,2,3,4); new p143.Solution().reorderList(h); ok(143, eq(toArr(h), new int[]{1,4,2,3}), "reorder"); }
        { Node a = new Node(7), b = new Node(13); a.next = b; b.random = a; Node cp = new p138.Solution().copyRandomList(a); ok(138, cp != a && cp.val==7 && cp.next.random==cp, "copyRand"); }

        // Topic 6: Binary Search (11)
        ok(704, new p704.Solution().search(new int[]{-1,0,3,5,9,12}, 9)==4 && new p704.Solution().search(new int[]{1}, 2)==-1, "bsearch");
        ok(35, new p35.Solution().searchInsert(new int[]{1,3,5,6}, 2)==1, "searchInsert");
        ok(34, eq(new p34.Solution().searchRange(new int[]{5,7,7,8,8,10}, 8), new int[]{3,4}) && eq(new p34.Solution().searchRange(new int[]{}, 1), new int[]{-1,-1}), "searchRange");
        ok(69, new p69.Solution().mySqrt(8)==2 && new p69.Solution().mySqrt(2147395599)==46339, "sqrt_overflow");
        { VersionControl.BAD = 4; ok(278, new p278.Solution().firstBadVersion(5)==4, "firstBad"); }
        ok(162, new p162.Solution().findPeakElement(new int[]{1,2,3,1})==2, "peak");
        ok(33, new p33.Solution().search(new int[]{4,5,6,7,0,1,2}, 0)==4 && new p33.Solution().search(new int[]{4,5,6,7,0,1,2}, 3)==-1, "searchRot");
        ok(153, new p153.Solution().findMin(new int[]{3,4,5,1,2})==1, "findMinRot");
        ok(74, new p74.Solution().searchMatrix(new int[][]{{1,3,5,7},{10,11,16,20}}, 3), "searchMat");
        ok(875, new p875.Solution().minEatingSpeed(new int[]{3,6,7,11}, 8)==4, "koko");
        ok(4, Math.abs(new p4.Solution().findMedianSortedArrays(new int[]{1,3}, new int[]{2}) - 2.0) < 1e-6 && Math.abs(new p4.Solution().findMedianSortedArrays(new int[]{1,2}, new int[]{3,4}) - 2.5) < 1e-6, "median");

        // Topic 7: Trees (20)
        TreeNode tr = tn(1, tn(2, tn(4,null,null), tn(5,null,null)), tn(3,null,null));
        ok(144, new p144.Solution().preorderTraversal(tr).equals(Arrays.asList(1,2,4,5,3)), "pre");
        ok(94, new p94.Solution().inorderTraversal(tr).equals(Arrays.asList(4,2,5,1,3)), "in");
        ok(145, new p145.Solution().postorderTraversal(tr).equals(Arrays.asList(4,5,2,3,1)), "post");
        ok(102, new p102.Solution().levelOrder(tr).size()==3, "level");
        ok(199, new p199.Solution().rightSideView(tr).equals(Arrays.asList(1,3,5)), "rightView");
        ok(104, new p104.Solution().maxDepth(tr)==3 && new p104.Solution().maxDepth(null)==0, "maxDepth");
        ok(111, new p111.Solution().minDepth(tn(1, null, tn(2, null, null)))==2 && new p111.Solution().minDepth(null)==0, "minDepth_skew");
        ok(226, new p226.Solution().invertTree(tn(2, tn(1,null,null), tn(3,null,null))).left.val==3, "invert");
        ok(101, new p101.Solution().isSymmetric(tn(1, tn(2,null,null), tn(2,null,null))), "sym");
        ok(100, new p100.Solution().isSameTree(tr, tr) && !new p100.Solution().isSameTree(tr, null), "same");
        ok(543, new p543.Solution().diameterOfBinaryTree(tr)==3, "diameter");
        ok(110, new p110.Solution().isBalanced(tr) && !new p110.Solution().isBalanced(tn(1,tn(2,tn(3,null,null),null),null)), "balanced");
        ok(112, new p112.Solution().hasPathSum(tr, 7) && !new p112.Solution().hasPathSum(tr, 1), "pathSum");
        ok(124, new p124.Solution().maxPathSum(tn(-3,null,null))==-3 && new p124.Solution().maxPathSum(tn(-10,tn(9,null,null),tn(20,tn(15,null,null),tn(7,null,null))))==42, "maxPathSum");
        { TreeNode bt = new p105.Solution().buildTree(new int[]{3,9,20,15,7}, new int[]{9,3,15,20,7}); ok(105, bt.val==3 && bt.right.left.val==15, "buildTree"); }
        { TreeNode ft = tn(1, tn(2,tn(3,null,null),tn(4,null,null)), tn(5,null,null)); new p114.Solution().flatten(ft); ok(114, ft.left==null && ft.right.val==2 && ft.right.right.val==3, "flatten"); }
        ok(98, new p98.Solution().isValidBST(tn(2,tn(1,null,null),tn(3,null,null))) && !new p98.Solution().isValidBST(tn(Integer.MIN_VALUE, tn(Integer.MIN_VALUE,null,null), null)), "validBST");
        ok(230, new p230.Solution().kthSmallest(tn(3,tn(1,null,tn(2,null,null)),tn(4,null,null)), 1)==1, "kthSmall");
        { TreeNode p = tn(5,null,null), q = tn(1,null,null), r = tn(3,p,q); ok(236, new p236.Solution().lowestCommonAncestor(r,p,q)==r, "LCA"); }
        { p297.Codec cd = new p297.Codec(); String s = cd.serialize(tr); ok(297, cd.deserialize(cd.serialize(null))==null && new p100.Solution().isSameTree(tr, cd.deserialize(s)), "codec"); }

        // Topic 8: Graph BFS/DFS (12)
        ok(200, new p200.Solution().numIslands(new char[][]{{'1','1','0'},{'0','1','0'},{'0','0','1'}})==2, "islands");
        ok(695, new p695.Solution().maxAreaOfIsland(new int[][]{{1,1,0},{0,1,0},{0,0,1}})==3, "maxAreaIsl");
        ok(994, new p994.Solution().orangesRotting(new int[][]{{2,1,1},{1,1,0},{0,1,1}})==4, "oranges");
        { char[][] b = {{'X','X','X'},{'X','O','X'},{'X','X','X'}}; new p130.Solution().solve(b); ok(130, b[1][1]=='X', "surrounded"); }
        ok(417, new p417.Solution().pacificAtlantic(new int[][]{{1,2,2},{3,2,3},{2,4,5}}).size()>0, "pacAtl");
        ok(207, new p207.Solution().canFinish(2, new int[][]{{1,0}}) && !new p207.Solution().canFinish(2, new int[][]{{1,0},{0,1}}), "courseI");
        ok(210, eq(new p210.Solution().findOrder(2, new int[][]{{1,0}}), new int[]{0,1}), "courseII");
        ok(127, new p127.Solution().ladderLength("hit","cog",Arrays.asList("hot","dot","dog","lot","log","cog"))==5, "ladder");
        ok(79, new p79.Solution().exist(new char[][]{{'A','B'},{'C','D'}}, "ABDC"), "wordSearch");
        ok(733, new p733.Solution().floodFill(new int[][]{{1,1,1},{1,1,0}}, 1, 1, 2)[0][0]==2, "floodFill");
        ok(547, new p547.Solution().findCircleNum(new int[][]{{1,1,0},{1,1,0},{0,0,1}})==2, "provinces");
        ok(743, new p743.Solution().networkDelayTime(new int[][]{{2,1,1},{2,3,1},{3,4,1}}, 4, 2)==2, "netDelay");

        // Topic 9: Backtracking (11)
        ok(46, new p46.Solution().permute(new int[]{1,2,3}).size()==6, "permute");
        ok(47, new p47.Solution().permuteUnique(new int[]{1,1,2}).size()==3, "permuteII");
        ok(78, new p78.Solution().subsets(new int[]{1,2,3}).size()==8, "subsets");
        ok(90, new p90.Solution().subsetsWithDup(new int[]{1,2,2}).size()==6, "subsetsII");
        ok(77, new p77.Solution().combine(4, 2).size()==6, "combine");
        ok(39, new p39.Solution().combinationSum(new int[]{2,3,6,7}, 7).size()==2, "combSum");
        ok(40, new p40.Solution().combinationSum2(new int[]{10,1,2,7,6,1,5}, 8).size()==4, "combSumII");
        ok(17, new p17.Solution().letterCombinations("23").size()==9 && new p17.Solution().letterCombinations("").isEmpty(), "letterComb");
        ok(22, new p22.Solution().generateParenthesis(3).size()==5, "genParen");
        ok(131, new p131.Solution().partition("aab").size()==2, "partitionPal");
        ok(51, new p51.Solution().solveNQueens(4).size()==2, "nQueens");

        // Topic 10: Greedy & Intervals (10)
        ok(121, new p121.Solution().maxProfit(new int[]{7,1,5,3,6,4})==5, "stockI");
        ok(122, new p122.Solution().maxProfit(new int[]{7,1,5,3,6,4})==7, "stockII");
        ok(55, new p55.Solution().canJump(new int[]{2,3,1,1,4}) && !new p55.Solution().canJump(new int[]{3,2,1,0,4}), "canJump");
        ok(45, new p45.Solution().jump(new int[]{2,3,1,1,4})==2, "jumpII");
        ok(56, new p56.Solution().merge(new int[][]{{1,3},{2,6},{8,10}}).length==2, "mergeInt");
        ok(57, new p57.Solution().insert(new int[][]{{1,3},{6,9}}, new int[]{2,5}).length==2, "insertInt");
        ok(435, new p435.Solution().eraseOverlapIntervals(new int[][]{{1,2},{2,3},{3,4},{1,3}})==1, "eraseOverlap");
        ok(452, new p452.Solution().findMinArrowShots(new int[][]{{10,16},{2,8},{1,6},{7,12}})==2, "arrows");
        ok(763, new p763.Solution().partitionLabels("ababcbacadefegdehijhklij").equals(Arrays.asList(9,7,8)), "partLbl");
        ok(134, new p134.Solution().canCompleteCircuit(new int[]{1,2,3,4,5}, new int[]{3,4,5,1,2})==3, "gas");

        // Topic 11: DP (16)
        ok(70, new p70.Solution().climbStairs(5)==8, "climb");
        ok(198, new p198.Solution().rob(new int[]{2,7,9,3,1})==12, "rob");
        ok(213, new p213.Solution().rob(new int[]{2,3,2})==3, "robII");
        ok(53, new p53.Solution().maxSubArray(new int[]{-2,1,-3,4,-1,2,1,-5,4})==6, "maxSub");
        ok(152, new p152.Solution().maxProduct(new int[]{2,3,-2,4})==6 && new p152.Solution().maxProduct(new int[]{-2,0,-1})==0, "maxProd");
        ok(322, new p322.Solution().coinChange(new int[]{1,2,5}, 11)==3 && new p322.Solution().coinChange(new int[]{2}, 3)==-1, "coin");
        ok(518, new p518.Solution().change(5, new int[]{1,2,5})==4, "coinII");
        ok(416, new p416.Solution().canPartition(new int[]{1,5,11,5}) && !new p416.Solution().canPartition(new int[]{1,2,3,5}), "canPart");
        ok(300, new p300.Solution().lengthOfLIS(new int[]{10,9,2,5,3,7,101,18})==4, "LIS");
        ok(62, new p62.Solution().uniquePaths(3,7)==28, "uniqPath");
        ok(64, new p64.Solution().minPathSum(new int[][]{{1,3,1},{1,5,1},{4,2,1}})==7, "minPath");
        ok(1143, new p1143.Solution().longestCommonSubsequence("abcde","ace")==3, "LCS");
        ok(72, new p72.Solution().minDistance("horse","ros")==3, "editDist");
        ok(5, new p5.Solution().longestPalindrome("babad").length()==3, "longPal");
        ok(139, new p139.Solution().wordBreak("leetcode", Arrays.asList("leet","code")), "wordBreak");
        ok(279, new p279.Solution().numSquares(12)==3, "squares");

        // Topic 12: Heap, Design & Bits (8)
        { p146.LRUCache lru = new p146.LRUCache(2); lru.put(1,1); lru.put(2,2); int g1=lru.get(1); lru.put(3,3); ok(146, g1==1 && lru.get(2)==-1 && lru.get(3)==3, "LRU"); }
        ok(215, new p215.Solution().findKthLargest(new int[]{3,2,1,5,6,4}, 2)==5, "kthLarge");
        ok(347, new p347.Solution().topKFrequent(new int[]{1,1,1,2,2,3}, 2).length==2, "topK");
        { p295.MedianFinder mf = new p295.MedianFinder(); mf.addNum(1); mf.addNum(2); double m1=mf.findMedian(); mf.addNum(3); ok(295, Math.abs(m1-1.5)<1e-6 && Math.abs(mf.findMedian()-2.0)<1e-6, "medianStream"); }
        { p208.Trie tr2 = new p208.Trie(); tr2.insert("apple"); ok(208, tr2.search("apple") && !tr2.search("app") && tr2.startsWith("app"), "Trie"); }
        ok(136, new p136.Solution().singleNumber(new int[]{4,1,2,1,2})==4, "singleNum");
        ok(191, new p191.Solution().hammingWeight(0b1011)==3 && new p191.Solution().hammingWeight(-1)==32, "hamming_neg");
        ok(338, eq(new p338.Solution().countBits(5), new int[]{0,1,1,2,1,2}), "countBits");

        System.out.println("RUNTIME PASSED: " + passed + " / 150");
        if (passed != 150) throw new AssertionError("Expected 150, got " + passed);
    }
}
'''
    rpath = os.path.join(tmp, "TestAll150.java")
    with open(rpath, "w", encoding="utf-8") as f:
        f.write(runner)
    java_files.append(rpath)

    out_dir = os.path.join(tmp, "bin")
    os.makedirs(out_dir)
    rc = subprocess.run(["javac", "-d", out_dir] + java_files, capture_output=True, text=True)
    if rc.returncode != 0:
        print("JAVAC ERROR:\n", rc.stderr)
        raise SystemExit(1)
    rr = subprocess.run(["java", "-cp", out_dir, "TestAll150"], capture_output=True, text=True)
    print(rr.stdout.strip())
    if rr.returncode != 0:
        print("JAVA ERROR:\n", rr.stderr)
        raise SystemExit(1)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
