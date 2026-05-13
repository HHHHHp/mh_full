import argparse
import sys

from modules import FlowController


def main():
    # parser = argparse.ArgumentParser(description="梦幻西游游戏脚本")
    # parser.add_argument(
    #     "--task",
    #     type=str,
    #     default="all",
    #     choices=["shimen", "zhuigui", "all"],
    #     help="选择要执行的任务: shimen(师门任务), zhuigui(捉鬼任务), all(全部)"
    # )
    # parser.add_argument(
    #     "--login",
    #     action="store_true",
    #     help="执行登录流程"
    # )

    # args = parser.parse_args()

    controller = FlowController()

    # if args.login:
    #     controller.login()
    #     if not controller.wait_for_game_ready():
    #         print("游戏未就绪，程序退出")
    #         sys.exit(1)

    success = controller.run_task("shimen")

    if success:
        print(f"任务 {args.task} 执行完成")
        sys.exit(0)
    else:
        print(f"任务 {args.task} 执行失败")
        sys.exit(1)


if __name__ == "__main__":
    main()
